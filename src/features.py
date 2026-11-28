"""Bước 3 – Biến đổi dữ liệu: tạo đặc trưng, rời rạc hóa giá, chia train/test.

Cách chạy (từ thư mục gốc dự án):
    python src/features.py

Đầu vào : data/processed/hanoi_clean.csv           (do src/preprocess.py tạo)
Đầu ra  : data/processed/train.csv, test.csv        (80/20, random_state=42)
          reports/price_class_thresholds.csv        (ngưỡng 3 phân khúc giá, tính trên train)
          reports/district_price_level.csv          (trung vị giá/m² theo quận, tính trên train)

Các bước:
 1. Gộp quận/huyện có dưới 30 tin thành "Khác"
 2. Cờ nhà kinh doanh `is_commercial` trích từ tiêu đề (CCMN, CHDV, khách sạn, tòa nhà...)
 3. Biến đổi log: log_price = ln(giá tỷ), log_area = ln(diện tích)
 4. Chia train/test 80/20, phân tầng theo 10 nhóm phân vị của giá
 5. Rời rạc hóa giá thành 3 lớp Thấp / Trung bình / Cao theo phân vị 33%/66% của train

Dùng lại trong src/train.py và app/app.py:
    from features import load_split, build_preprocessor, FEATURE_COLS, price_to_class
"""
import os
import re

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_PATH = os.path.join(ROOT, "data", "processed", "hanoi_clean.csv")
TRAIN_PATH = os.path.join(ROOT, "data", "processed", "train.csv")
TEST_PATH = os.path.join(ROOT, "data", "processed", "test.csv")
THRESH_PATH = os.path.join(ROOT, "reports", "price_class_thresholds.csv")
LEVEL_PATH = os.path.join(ROOT, "reports", "district_price_level.csv")

RANDOM_STATE = 42
TEST_SIZE = 0.2
MIN_DISTRICT = 30                # quận có ít tin hơn ngưỡng này được gộp vào "Khác"
OTHER = "Khác"
CLASS_QUANTILES = (0.33, 0.66)
CLASS_LABELS = ["Thấp", "Trung bình", "Cao"]

# Từ khóa nhận diện nhà dùng để kinh doanh (định giá theo dòng tiền / số phòng cho thuê)
COMMERCIAL_PATTERN = re.compile(
    r"\bccmn\b|\bccmini\b|\bcc mini\b|chung cư mini|\bchdv\b|căn hộ dịch vụ"
    r"|(?<!gần )(?<!cạnh )(?<!tựa )(?<!sát )(?<!view )khách sạn|nhà nghỉ|homestay"
    r"|tòa nhà|toà nhà|building|tòa văn phòng|toà văn phòng"
    r"|dòng tiền"
    r"|\b\d{2}\s*(?:pn|pkk|phòng|ph|p)\b(?!\s*(?:ra|đi|tới|đến|xe|lái|chạy))"   # >= 10 phòng (bỏ "15p ra phố")
)

# Danh sách đặc trưng cho mô hình (không có price_per_m2 – rò rỉ nhãn; không có name – văn bản)
NUM_FEATURES = ["log_area", "floor_count", "frontage_width", "bedroom_count", "bathroom_count"]
FLAG_FEATURES = ["floor_count_missing", "frontage_width_missing", "bedroom_count_missing",
                 "bathroom_count_missing", "is_commercial"]
CAT_FEATURES = ["district"]
FEATURE_COLS = NUM_FEATURES + FLAG_FEATURES + CAT_FEATURES

TARGET_REG = "price_billion"     # tỷ VNĐ
TARGET_LOG = "log_price"         # ln(tỷ VNĐ) – nên huấn luyện trên cột này rồi np.exp ngược lại
TARGET_CLS = "price_class"       # Thấp / Trung bình / Cao


def is_commercial(title) -> int:
    """1 nếu tiêu đề cho thấy nhà dùng để kinh doanh (CCMN, CHDV, khách sạn, tòa nhà, dòng tiền...)."""
    return int(bool(COMMERCIAL_PATTERN.search(str(title).lower())))


def group_districts(s: pd.Series, keep: list) -> pd.Series:
    """Quận không nằm trong danh sách giữ lại -> "Khác"."""
    return s.where(s.isin(keep), OTHER)


def add_features(df: pd.DataFrame, keep_districts: list) -> pd.DataFrame:
    """Thêm district, is_commercial, log_area, log_price (nếu có giá)."""
    df = df.copy()
    df["district"] = group_districts(df["district_name"], keep_districts)
    if "is_commercial" not in df.columns:
        df["is_commercial"] = df["name"].map(is_commercial)
    df["log_area"] = np.log(df["area"])
    if TARGET_REG in df.columns:
        df[TARGET_LOG] = np.log(df[TARGET_REG])
    return df


def price_to_class(price, thresholds=None):
    """Đổi giá (tỷ VNĐ, số hoặc mảng) sang phân khúc theo ngưỡng của train."""
    if thresholds is None:
        thresholds = load_thresholds()
    bins = [-np.inf, thresholds[0], thresholds[1], np.inf]
    out = pd.cut(pd.Series(np.atleast_1d(price), dtype=float), bins=bins, labels=CLASS_LABELS)
    return out.astype(str).to_numpy(dtype=object) if np.ndim(price) else str(out.iloc[0])


def load_thresholds():
    t = pd.read_csv(THRESH_PATH)
    return float(t.loc[0, "nguong_tren_ty"]), float(t.loc[1, "nguong_tren_ty"])


def load_split():
    """Đọc train/test đã chia: trả về (train, test)."""
    return pd.read_csv(TRAIN_PATH), pd.read_csv(TEST_PATH)


def build_preprocessor(scale: bool = True):
    """ColumnTransformer dùng chung: one-hot quận, chuẩn hóa cột số (bật cho LR, KNN, K-means)."""
    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    return ColumnTransformer([
        ("num", StandardScaler() if scale else "passthrough", NUM_FEATURES),
        ("flag", "passthrough", FLAG_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_FEATURES),
    ])


def district_price_level(train: pd.DataFrame) -> pd.Series:
    """Mức giá khu vực: trung vị log(giá/m²) theo quận, tính trên train (dùng cho K-means và app)."""
    return np.log(train["price_per_m2"]).groupby(train["district"]).median().rename("log_ppm_quan")


# Phân cụm K-means (notebook 06): không dùng giá của chính căn nhà
CLUSTER_FEATURES = ["log_area", "floor_count", "frontage_width", "is_commercial", "log_ppm_quan"]
CLUSTER_K = 4
CLUSTER_NAMES = {
    0: "Nhà nhỏ ngoài trung tâm",
    1: "Nhà để ở nội thành",
    2: "Nhà cao tầng kinh doanh / CCMN",
    3: "Nhà diện tích lớn / mặt tiền rộng",
}


def add_cluster_features(df: pd.DataFrame) -> pd.DataFrame:
    """Thêm log_area và mức giá khu vực log_ppm_quan (tra theo quận từ reports/district_price_level.csv).

    Dùng được cho cả dữ liệu train/test và một dòng nhập từ app (cần area, district_name hoặc district).
    """
    df = df.copy()
    level = pd.read_csv(LEVEL_PATH).set_index("district")["log_ppm_quan"]
    if "district" not in df.columns:
        df["district"] = df["district_name"].where(df["district_name"].isin(level.index), OTHER)
    df["log_area"] = np.log(df["area"])
    df["log_ppm_quan"] = df["district"].map(level).fillna(level.get(OTHER, level.median()))
    return df


def main():
    from sklearn.model_selection import train_test_split

    df = pd.read_csv(CLEAN_PATH)
    print(f"Dữ liệu sạch: {len(df):,} dòng")

    # 1. Gộp quận ít tin (đếm số tin, không dùng giá nên không rò rỉ nhãn)
    counts = df["district_name"].value_counts()
    keep = sorted(counts[counts >= MIN_DISTRICT].index)
    rare = counts[counts < MIN_DISTRICT]
    print(f"Gộp {len(rare)} quận/huyện < {MIN_DISTRICT} tin ({rare.sum()} tin) thành '{OTHER}': "
          f"{', '.join(rare.index)}")

    # 2–3. Đặc trưng mới
    df = add_features(df, keep)
    print(f"Nhà kinh doanh (is_commercial = 1): {df['is_commercial'].sum():,} tin "
          f"({df['is_commercial'].mean():.1%})")

    # 4. Chia train/test, phân tầng theo 10 nhóm phân vị giá
    strata = pd.qcut(df[TARGET_LOG], 10, labels=False, duplicates="drop")
    train, test = train_test_split(df, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=strata)

    # 5. Rời rạc hóa giá theo phân vị của train (độ sâu bằng nhau)
    t1, t2 = train[TARGET_REG].quantile(list(CLASS_QUANTILES)).values
    for part in (train, test):
        part[TARGET_CLS] = price_to_class(part[TARGET_REG].values, (t1, t2))
    print(f"Ngưỡng phân khúc (train): Thấp ≤ {t1:g} tỷ < Trung bình ≤ {t2:g} tỷ < Cao")

    cols = [c for c in df.columns if c != "name"] + [TARGET_CLS]
    os.makedirs(os.path.dirname(THRESH_PATH), exist_ok=True)
    train[cols].to_csv(TRAIN_PATH, index=False, encoding="utf-8-sig")
    test[cols].to_csv(TEST_PATH, index=False, encoding="utf-8-sig")
    pd.DataFrame({
        "phan_khuc": CLASS_LABELS,
        "nguong_duoi_ty": [train[TARGET_REG].min(), t1, t2],
        "nguong_tren_ty": [t1, t2, train[TARGET_REG].max()],
        "so_tin_train": [int((train[TARGET_CLS] == c).sum()) for c in CLASS_LABELS],
        "so_tin_test": [int((test[TARGET_CLS] == c).sum()) for c in CLASS_LABELS],
    }).to_csv(THRESH_PATH, index=False, encoding="utf-8-sig")
    district_price_level(train).reset_index().to_csv(LEVEL_PATH, index=False, encoding="utf-8-sig")

    print(f"\nTrain: {len(train):,} dòng | Test: {len(test):,} dòng")
    print("Phân khúc (train):", train[TARGET_CLS].value_counts().to_dict())
    print("Phân khúc (test): ", test[TARGET_CLS].value_counts().to_dict())
    print(f"Đặc trưng mô hình: {FEATURE_COLS}")
    for p in (TRAIN_PATH, TEST_PATH, THRESH_PATH, LEVEL_PATH):
        print("Đã lưu:", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()
