"""Bước 1 – Thu thập: đọc các shard Parquet của bộ tinixai/vietnam-real-estates,
lọc tin đăng Hà Nội + loại nhà riêng, lưu dữ liệu thô và mẫu 5.000 dòng.

Cách chạy (từ thư mục gốc dự án):
    python src/load_data.py --explore   # xem thống kê nhanh, chưa ghi file
    python src/load_data.py             # lọc và ghi file

Đầu vào : data/raw/shard_*.parquet  (tải từ Hugging Face, không đẩy lên GitHub)
Đầu ra  : data/raw/hanoi_house_raw.csv       (toàn bộ nhà riêng Hà Nội)
          data/sample/hanoi_sample_5000.csv  (mẫu chia sẻ cho cả nhóm, có trên GitHub)
"""
import argparse
import glob
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
SAMPLE_DIR = os.path.join(ROOT, "data", "sample")

# Bỏ cột description (văn bản dài) để tiết kiệm bộ nhớ
COLUMNS = [
    "name", "property_type_name", "province_name", "district_name", "ward_name",
    "street_name", "project_name", "price", "area", "floor_count", "frontage_width",
    "house_depth", "road_width", "bedroom_count", "bathroom_count",
    "house_direction", "balcony_direction", "published_at",
]

PROVINCE = "Hà Nội"
# Bộ dữ liệu có 5 loại: Nhà, Đất, Căn hộ chung cư, Biệt thự/Nhà liền kề, Shophouse.
# Chỉ giữ "Nhà" (nhà riêng/nhà phố) để dữ liệu đồng nhất.
HOUSE_TYPES = ["Nhà"]
SAMPLE_SIZE = 5000
SEED = 42


def read_shards() -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(RAW_DIR, "shard_*.parquet")))
    if not files:
        raise SystemExit(f"Không thấy file shard_*.parquet trong {RAW_DIR}")
    parts = []
    for f in files:
        df = pd.read_parquet(f, columns=COLUMNS)
        df = df[df["province_name"].fillna("").str.contains(PROVINCE, case=False)]
        print(f"{os.path.basename(f)}: {len(df):,} tin Hà Nội")
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def filter_house(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["property_type_name"].isin(HOUSE_TYPES)].reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--explore", action="store_true", help="chỉ in thống kê, không ghi file")
    args = parser.parse_args()

    hn = read_shards()
    print(f"\nTổng tin Hà Nội: {len(hn):,}")
    print("\nLoại BĐS:\n", hn["property_type_name"].value_counts(dropna=False).to_string())

    house = filter_house(hn)
    print(f"\nNhà riêng Hà Nội: {len(house):,}")
    stats = house[["price", "area"]].apply(pd.to_numeric, errors="coerce").describe()
    print("\nThống kê price (VNĐ) / area (m²):\n", stats.to_string())
    print("\nTỷ lệ thiếu (%):\n", (house.isna().mean() * 100).round(1).to_string())

    if args.explore:
        return
    os.makedirs(SAMPLE_DIR, exist_ok=True)
    raw_path = os.path.join(RAW_DIR, "hanoi_house_raw.csv")
    house.to_csv(raw_path, index=False, encoding="utf-8-sig")
    sample = house.sample(min(SAMPLE_SIZE, len(house)), random_state=SEED)
    sample_path = os.path.join(SAMPLE_DIR, "hanoi_sample_5000.csv")
    sample.to_csv(sample_path, index=False, encoding="utf-8-sig")
    print(f"\nĐã lưu: {raw_path}\nĐã lưu: {sample_path}")


if __name__ == "__main__":
    main()
