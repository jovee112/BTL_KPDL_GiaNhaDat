"""Bước 2 – Tiền xử lý: làm sạch dữ liệu nhà riêng Hà Nội.

Cách chạy (từ thư mục gốc dự án):
    python src/preprocess.py

Đầu vào : data/raw/hanoi_house_raw.csv           (do src/load_data.py tạo)
Đầu ra  : data/processed/hanoi_clean.csv          (dữ liệu sạch cho EDA và mô hình)
          reports/preprocess_log.csv              (nhật ký số dòng qua từng bước, dùng cho báo cáo)

Các bước:
 1. Ép kiểu giá, bỏ tin thiếu giá (biến mục tiêu)
 2. Bỏ tin đăng lặp lại (cùng tiêu đề, giá làm tròn tới triệu, diện tích, quận)
 3. Sửa giá nhập theo nghìn đồng: giá < 1 tỷ được nhân 1.000 chỉ khi giá ghi
    trong tiêu đề xác nhận; còn lại giữ nguyên để bước 4 lọc
 4. Bỏ giá trị không hợp lý (diện tích, giá/m², số tầng, mặt tiền, số phòng)
 5. Bỏ ngoại lai giá/m² theo IQR trong từng quận
 6. Trích số tầng / mặt tiền từ tiêu đề khi cột bị thiếu
 7. Xử lý thiếu: bỏ cột thiếu > 60%, điền trung vị theo quận cho cột số
 8. Chuẩn hóa dữ liệu không nhất quán (khoảng trắng tên quận/phường, định dạng ngày)
    và đơn vị (giá -> tỷ VNĐ, thêm giá/m²)
"""
import os
import re

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(ROOT, "data", "raw", "hanoi_house_raw.csv")
OUT_PATH = os.path.join(ROOT, "data", "processed", "hanoi_clean.csv")
LOG_PATH = os.path.join(ROOT, "reports", "preprocess_log.csv")

# Ngưỡng hợp lý cho nhà riêng Hà Nội
AREA_RANGE = (10, 1000)          # m²
PPM_RANGE = (20, 2000)           # triệu VNĐ / m²
FLOOR_RANGE = (1, 15)            # tầng
FRONTAGE_RANGE = (1, 30)         # m
ROOM_MAX = 15                    # phòng ngủ / phòng tắm
MISSING_DROP = 0.60              # bỏ cột thiếu trên 60%
IQR_K = 1.5
TITLE_TOL = 0.15                 # giá sửa đơn vị phải lệch < 15% so với giá ghi trong tiêu đề

log = []


def step(name: str, df: pd.DataFrame, note: str = "") -> pd.DataFrame:
    before = log[-1]["so_dong_sau"] if log else len(df)
    log.append({"buoc": name, "so_dong_truoc": before, "so_dong_sau": len(df),
                "bi_loai": before - len(df), "ghi_chu": note})
    print(f"{name:<45} {before:>8,} -> {len(df):>8,}  {note}")
    return df


def ppm(df):
    """Giá / m² (triệu VNĐ)."""
    return df["price"] / df["area"] / 1e6


def extract_floor(title: str):
    """'4 tầng', '5T', '7 tầng' -> số tầng."""
    m = re.search(r"(\d{1,2})\s*(?:tầng|tang|t\b)", str(title).lower())
    return float(m.group(1)) if m else np.nan


def title_billion(title: str):
    """'giá 12,8 tỷ', '6.9 tỉ' -> giá ghi trong tiêu đề (tỷ VNĐ)."""
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:tỷ|tỉ|ty\b)", str(title).lower())
    return float(m.group(1).replace(",", ".")) if m else np.nan


def extract_frontage(title: str):
    """'MT 5m', 'mặt tiền 4.5m' -> mét mặt tiền."""
    m = re.search(r"(?:mt|mặt tiền)\s*:?\s*(\d+(?:[.,]\d+)?)\s*m", str(title).lower())
    return float(m.group(1).replace(",", ".")) if m else np.nan


def main():
    df = pd.read_csv(RAW_PATH)
    step("0. Dữ liệu thô (nhà riêng Hà Nội)", df)

    # 1. Biến mục tiêu
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["price"])
    df = step("1. Bỏ tin thiếu giá", df)

    # 2. Tin lặp. Giá làm tròn tới triệu đồng để bắt cả tin lệch vài đồng
    #    (vd 4.099.999.999 và 4.100.000.000), cùng độ chính xác với price_billion.
    price_key = (df["price"] / 1e6).round()
    df = df[~df.assign(_p=price_key).duplicated(subset=["name", "_p", "area", "district_name"])]
    df = step("2. Bỏ tin đăng lặp lại", df, "khóa: tiêu đề + giá (làm tròn triệu) + diện tích + quận")

    # 3. Giá < 1 tỷ: thường là nhập theo nghìn đồng, nhưng cũng có tin cho thuê
    #    (giá/tháng), tin điền giá/m² vào ô giá, hoặc nhà rẻ thật. Chỉ nhân 1000
    #    khi giá ghi trong tiêu đề xác nhận; các tin còn lại giữ nguyên giá, tin
    #    nào có giá/m² vô lý sẽ bị loại ở bước 4a.
    small = df["price"] < 1e9
    title_b = df["name"].map(title_billion)
    fix = small & ((df["price"] * 1000 / 1e9 - title_b).abs() / title_b < TITLE_TOL)
    df.loc[fix, "price"] = df.loc[fix, "price"] * 1000
    step("3. Sửa giá nhập sai đơn vị (×1000)", df,
         f"nhân 1000 cho {int(fix.sum())} tin có giá trong tiêu đề xác nhận; "
         f"{int((small & ~fix).sum())} tin giá < 1 tỷ còn lại giữ nguyên")

    # 4. Giá trị không hợp lý
    df = df[df["area"].between(*AREA_RANGE) & ppm(df).between(*PPM_RANGE)]
    df = step("4a. Bỏ diện tích / giá/m² vô lý", df,
              f"area {AREA_RANGE} m², giá/m² {PPM_RANGE} tr")
    df.loc[~df["floor_count"].between(*FLOOR_RANGE), "floor_count"] = np.nan
    df.loc[~df["frontage_width"].between(*FRONTAGE_RANGE), "frontage_width"] = np.nan
    for c in ["bedroom_count", "bathroom_count"]:
        df.loc[df[c] > ROOM_MAX, c] = np.nan
    step("4b. Đặt NaN cho số tầng/mặt tiền/số phòng vô lý", df, "không bỏ dòng")

    # 5. Ngoại lai giá/m² theo IQR trong từng quận (trên log giá/m²)
    lp = np.log(ppm(df))
    q1 = lp.groupby(df["district_name"]).transform(lambda s: s.quantile(0.25))
    q3 = lp.groupby(df["district_name"]).transform(lambda s: s.quantile(0.75))
    iqr = q3 - q1
    df = df[lp.between(q1 - IQR_K * iqr, q3 + IQR_K * iqr)]
    df = step("5. Bỏ ngoại lai giá/m² (IQR theo quận)", df, f"k = {IQR_K}, trên log(giá/m²)")

    # 6. Trích thông tin từ tiêu đề
    miss_f, miss_m = df["floor_count"].isna().mean(), df["frontage_width"].isna().mean()
    df["floor_count"] = df["floor_count"].fillna(df["name"].map(extract_floor).where(lambda s: s.between(*FLOOR_RANGE)))
    df["frontage_width"] = df["frontage_width"].fillna(df["name"].map(extract_frontage).where(lambda s: s.between(*FRONTAGE_RANGE)))
    step("6. Trích số tầng / mặt tiền từ tiêu đề", df,
         f"thiếu số tầng {miss_f:.1%} -> {df['floor_count'].isna().mean():.1%}; "
         f"thiếu mặt tiền {miss_m:.1%} -> {df['frontage_width'].isna().mean():.1%}")

    # 7. Thiếu dữ liệu
    miss = df.isna().mean()
    drop_cols = [c for c in miss[miss > MISSING_DROP].index]
    df = df.drop(columns=drop_cols + ["street_name", "province_name", "property_type_name"])
    num_cols = ["floor_count", "frontage_width", "bedroom_count", "bathroom_count"]
    for c in num_cols:
        df[c + "_missing"] = df[c].isna().astype(int)
        df[c] = df[c].fillna(df.groupby("district_name")[c].transform("median")).fillna(df[c].median())
    df["ward_name"] = df["ward_name"].fillna("Không rõ")
    step("7. Xử lý thiếu", df, f"bỏ cột thiếu > {MISSING_DROP:.0%}: {', '.join(drop_cols)}; "
         "điền trung vị theo quận cho cột số, thêm cờ *_missing")

    # 8. Không nhất quán
    for c in ["district_name", "ward_name"]:
        df[c] = df[c].str.strip().str.replace(r"\s+", " ", regex=True)
    df["published_at"] = pd.to_datetime(df["published_at"], format="ISO8601").dt.date
    df["price_billion"] = (df["price"] / 1e9).round(3)
    df["price_per_m2"] = (ppm(df)).round(2)     # triệu VNĐ / m²
    df = df.drop(columns=["price"]).reset_index(drop=True)
    step("8. Chuẩn hóa không nhất quán + đơn vị", df, "giá -> tỷ VNĐ, thêm giá/m² (triệu)")

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    df.to_csv(OUT_PATH, index=False, encoding="utf-8-sig")
    pd.DataFrame(log).to_csv(LOG_PATH, index=False, encoding="utf-8-sig")
    print(f"\nCột cuối: {list(df.columns)}")
    print(f"Đã lưu: {OUT_PATH}\nĐã lưu: {LOG_PATH}")


if __name__ == "__main__":
    main()
