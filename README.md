# Dự đoán giá nhà đất Hà Nội – BTL Khai phá dữ liệu

Bài tập lớn môn Khai phá dữ liệu (GV: TS. Trần Mạnh Tuấn), Trường Đại học Thủy Lợi.

Dự đoán giá nhà riêng tại Hà Nội bằng hồi quy, phân lớp phân khúc giá (ID3, Naive Bayes, KNN) và phân cụm K-means, kèm web demo Streamlit.

## Thành viên

| Thành viên | Vai trò |
| --- | --- |
| TV1 | Trưởng nhóm – dữ liệu, tiền xử lý |
| TV2 | EDA, biến đổi, phân cụm |
| TV3 | Mô hình hồi quy, phân lớp |
| TV4 | Web demo, tài liệu |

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

## Chạy web demo

```bash
streamlit run app/app.py
```

## Dữ liệu

[tinixai/vietnam-real-estates](https://huggingface.co/datasets/tinixai/vietnam-real-estates) (CC BY-NC 4.0), lọc Hà Nội – nhà riêng.
