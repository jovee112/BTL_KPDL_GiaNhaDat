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
data/sample/       mẫu 5.000 dòng
data/processed/    hanoi_clean.csv, train.csv, test.csv
notebooks/         01_thu_thap, 02_tien_xu_ly, 03_eda, 04_hoi_quy, 05_phan_lop, 06_phan_cum
src/               load_data.py, preprocess.py, features.py, train.py
models/            mô hình đã huấn luyện *.joblib (không đẩy lên GitHub, phải tự tạo)
reports/           bảng kết quả *.csv; reports/figures/ chứa biểu đồ cho báo cáo
app/app.py         web demo Streamlit
docs/              báo cáo hoàn chỉnh (BaoCao_KPDL_HoanChinh.docx)
```

## Cài đặt

Dùng Python 3.12, tạo môi trường ảo `.venv` trong thư mục gốc dự án:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS
pip install -r requirements.txt
```

Mọi lệnh bên dưới đều chạy từ **thư mục gốc dự án**. Trong VS Code, chọn interpreter `.venv` rồi bấm ▷ Run Python File.

## Chạy pipeline dữ liệu

1. Tải `shard_0000.parquet`, `shard_0001.parquet` từ [Hugging Face](https://huggingface.co/datasets/tinixai/vietnam-real-estates/tree/main) vào `data/raw/`
2. `python src/load_data.py` → `data/raw/hanoi_house_raw.csv`, `data/sample/hanoi_sample_5000.csv`
3. `python src/preprocess.py` → `data/processed/hanoi_clean.csv`, `reports/preprocess_log.csv`

Không cần chạy lại bước 1–3 nếu chỉ làm EDA/mô hình: dùng luôn `data/processed/hanoi_clean.csv` có sẵn trong repo.

## Biến đổi, huấn luyện mô hình

Chạy theo đúng thứ tự (bước sau dùng kết quả của bước trước):

| # | Lệnh | Kết quả |
| --- | --- | --- |
| 4 | `python src/features.py` | `data/processed/train.csv`, `test.csv` (80/20, `random_state=42`); `reports/price_class_thresholds.csv`, `reports/district_price_level.csv` |
| 5 | Chạy `notebooks/03_eda.ipynb` (không bắt buộc) | Biểu đồ `reports/figures/03_*.png`, `reports/hypothesis_tests.csv` |
| 6 | `python src/train.py` (hoặc chạy notebook 04, 05) | `models/best_regressor.joblib`, `models/best_classifier.joblib`; `reports/results.csv`, `reports/confusion_matrices.csv`, biểu đồ `reports/figures/04_*.png`, `05_*.png` |
| 7 | Chạy `notebooks/06_phan_cum.ipynb` | `models/kmeans.joblib`, `reports/cluster_profile.csv`, `reports/figures/06_*.png` |

- Bước 4 có thể bỏ qua vì `train.csv`, `test.csv` đã có trong repo.
- Thư mục `models/` không có trên GitHub, nên mỗi máy phải tự chạy bước 6–7 một lần.
- `train.py` mặc định chạy 5-fold CV trên toàn bộ tập train nên mất vài phút. Muốn nhanh hơn thì dùng `python src/train.py --cv-sample-size 10000` (CV trên mẫu 10.000 dòng), nhưng cách này có thể chọn sai mô hình tốt nhất. Mô hình cuối luôn được huấn luyện trên toàn bộ train.
- Chỉ chạy một bài toán: thêm `--task regression` hoặc `--task classification`.
- Notebook 04–05 gọi lại `train.py`, chạy notebook là ghi đè `reports/results.csv` và `models/`.
- Chạy notebook bằng Jupyter/VS Code, hoặc dùng lệnh: `jupyter nbconvert --to notebook --execute --inplace notebooks/06_phan_cum.ipynb`.

## Kết quả mô hình

Tập test 20.369 tin (`reports/results.csv`); mô hình tốt nhất chọn theo 5-fold CV trên toàn bộ 81.473 tin train.

| Bài toán | Mô hình được chọn | Kết quả trên tập test |
| --- | --- | --- |
| Hồi quy giá | Random Forest (học trên ln giá) | MAE 3,41 tỷ · RMSE 8,80 tỷ · R² 0,866 |
| Phân lớp phân khúc | ID3 (cây quyết định, entropy) | Accuracy 0,777 · F1 0,776 |
| Phân cụm | K-means, k = 4 | 4 cụm, hồ sơ trong `reports/cluster_profile.csv` |

Đặc trưng dùng chung của `src/features.py` cộng thêm tên phường (`ward_name`).

## Chạy web demo

```bash
streamlit run app/app.py
```

Trình duyệt mở `http://localhost:8501`. Nhập quận/huyện, phường/xã (không bắt buộc), diện tích, số tầng, mặt tiền, số phòng, và chọn có phải nhà kinh doanh không. App trả về:

- **Giá dự đoán** (tỷ VNĐ) và đơn giá (triệu VNĐ/m²), so với trung vị giá/m² của quận.
- **Phân khúc giá** Thấp / Trung bình / Cao: theo mô hình phân lớp, và theo ngưỡng phân vị 33%/66% áp vào giá dự đoán.
- **Cụm K-means**: tên cụm và đặc điểm nhà điển hình của cụm.

Với các trường số không biết giá trị, tích "Không rõ": app điền trung vị của quận, giống bước tiền xử lý. Nếu chưa có file trong `models/`, app vẫn chạy nhưng hiện cảnh báo và tạm tính giá bằng diện tích × trung vị giá/m² của quận.

## Kiểm thử

```bash
pytest                  # toàn bộ (~30 giây)
pytest -m "not slow"    # bỏ test huấn luyện thử và test giao diện (~10 giây)
```

Bộ test trong `tests/` gồm:
- `test_data.py`: dữ liệu sạch, train/test, ngưỡng phân khúc, mức giá khu vực.
- `test_features.py`: các hàm trong `src/features.py`.
- `test_train.py`: huấn luyện thử `src/train.py` trên mẫu nhỏ.
- `test_app.py`: hàm và giao diện của app, cả khi có và khi chưa có mô hình.

Các test cần `models/*.joblib` sẽ tự bỏ qua nếu máy chưa huấn luyện.

## Dữ liệu

[tinixai/vietnam-real-estates](https://huggingface.co/datasets/tinixai/vietnam-real-estates) (CC BY-NC 4.0), lọc Hà Nội – loại "Nhà": 127.917 tin thô → 101.842 tin sau làm sạch.
