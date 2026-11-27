# Dự đoán giá nhà đất Hà Nội – BTL Khai phá dữ liệu

Bài tập lớn môn Khai phá dữ liệu (GV: TS. Trần Mạnh Tuấn), Trường Đại học Thủy Lợi.

Dự đoán giá nhà riêng tại Hà Nội bằng hồi quy, phân lớp phân khúc giá (ID3, Naive Bayes, KNN) và phân cụm K-means, kèm web demo Streamlit.

## Thành viên

| Thành viên | Vai trò |
| --- | --- |
| Hà Tuấn Phong | Trưởng nhóm – dữ liệu, tiền xử lý |
| Dương Hồng Phúc | EDA, biến đổi, phân cụm |
| Hoàng Việt Trung | Mô hình hồi quy, phân lớp |
| Nguyễn Lại Trung Cần | Web demo, tài liệu |

## Cấu trúc thư mục

```
data/raw/          dữ liệu gốc (không đẩy lên GitHub)
data/processed/    dữ liệu đã làm sạch, train/test
notebooks/         notebook khám phá theo từng bước
src/               code dùng chung (tải dữ liệu, tiền xử lý, huấn luyện)
models/            mô hình đã huấn luyện (*.joblib)
reports/figures/   biểu đồ cho báo cáo
app/               web demo Streamlit
docs/              báo cáo
```

## Cài đặt

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Chạy pipeline dữ liệu

1. Tải `shard_0000.parquet`, `shard_0001.parquet` từ [Hugging Face](https://huggingface.co/datasets/tinixai/vietnam-real-estates/tree/main) vào `data/raw/`
2. `python src/load_data.py` → `data/raw/hanoi_house_raw.csv`, `data/sample/hanoi_sample_5000.csv`
3. `python src/preprocess.py` → `data/processed/hanoi_clean.csv`, `reports/preprocess_log.csv`

Không cần chạy lại bước 1–2 nếu chỉ làm EDA/mô hình: dùng luôn `data/processed/hanoi_clean.csv` có sẵn trong repo.

## Chạy web demo

```bash
streamlit run app/app.py
```

## Dữ liệu

[tinixai/vietnam-real-estates](https://huggingface.co/datasets/tinixai/vietnam-real-estates) (CC BY-NC 4.0), lọc Hà Nội – loại "Nhà": 127.917 tin thô → 101.921 tin sau làm sạch.
