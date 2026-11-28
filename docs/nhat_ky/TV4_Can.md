# Nhật ký công việc – TV4 Nguyễn Lại Trung Cần

**Vai trò:** Web demo, tài liệu
**Phụ trách:** `app/app.py`, README, TLTK

<!--
Ghi ngắn 3–5 dòng sau mỗi việc nhỏ. Mục mới nhất ở cuối file.

## dd/mm – Tên việc
- **Làm gì:**
- **Phát hiện / vấn đề:**
- **Quyết định:** (và lý do, phương án đã thử rồi bỏ nếu có)
- **Kết quả:** file, số liệu, commit
-->

## 28/11 – Gộp `eda`, `model` vào `app` và dựng `app/app.py`
- **Làm gì:** gộp nhánh `eda` (TV2) và `model` (TV3) vào `app`; viết web demo Streamlit: nhập quận, phường, diện tích, số tầng, mặt tiền, số phòng, cờ kinh doanh → giá dự đoán, phân khúc, cụm K-means; thêm tab hồ sơ 4 cụm và tab kết quả đánh giá mô hình.
- **Phát hiện / vấn đề:**
  - `train.py` (TV3) dùng `district_name` + `ward_name` và giá gốc; `features.py` (TV2) dùng `district` + `is_commercial` + `log_price`. Ngưỡng phân khúc của hai bên lệch nhau (8,5/15,79 tỷ so với 8,45/15,5 tỷ).
  - Random Forest học trên giá gốc nên ngoại suy kém với nhà diện tích lớn ở huyện xa (vd Mê Linh 500 m² ra 209 triệu/m², trong khi trung vị của huyện là 56 triệu/m²).
- **Quyết định:**
  - Dựng 1 dòng đầu vào chứa đủ mọi cột của cả hai cách (`build_input`). Pipeline chọn cột theo tên nên app chạy được dù TV3 chốt đặc trưng theo cách nào. Mô hình có thể lưu dạng Pipeline hoặc dict `{pipeline, features, target}`; nếu `target = "log_price"` thì app lấy `exp()`.
  - Trường "Không rõ": điền trung vị theo quận (tính trên train) và bật cờ `*_missing = 1`, giống tiền xử lý của TV1.
  - Thiếu file `.joblib` thì app vẫn chạy: giá = diện tích × trung vị giá/m² của quận, phân khúc theo ngưỡng của `price_class_thresholds.csv`, cụm không hiển thị.
  - Hiển thị cả phân khúc theo mô hình phân lớp và phân khúc theo giá dự đoán.
- **Kết quả:**
  - Chạy thử bằng `streamlit.testing`, cả khi có và khi chưa có mô hình: không lỗi ở các trường hợp biên (15 m², 500 m², huyện ít tin, để trống mọi trường).
  - Tự tạo mô hình trên máy bằng `train.py` với toàn bộ 101.842 dòng (RF: MAE trên test 3,57 tỷ, R² 0,831; ID3: F1 0,778) và K-means như notebook 06. 6 căn lấy ngẫu nhiên trong `test.csv` đều dự đoán đúng phân khúc.

## 28/11 – Cập nhật README
- **Làm gì:** sửa phần cài đặt sang `.venv` (Python 3.12), thêm bảng thứ tự chạy `features.py` → `train.py` → notebook 06 → app, mô tả cách dùng web demo; cập nhật cấu trúc thư mục.
- **Quyết định:** ghi rõ `models/` không có trên GitHub nên mỗi máy phải tự chạy bước 6–7; nêu cách thử nhanh `--max-rows 5000`.
- **Kết quả:** `README.md`.
