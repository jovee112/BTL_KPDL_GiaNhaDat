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

## 28/11 – Sửa `train.py` (TV3) cho khớp `features.py` (TV2) và app
- **Làm gì:** sửa `src/train.py` và notebook 04–05 để dùng chung train/test, đặc trưng và ngưỡng phân khúc của `features.py`; chạy lại 2 notebook trên toàn bộ dữ liệu, cập nhật `reports/results.csv`, `reports/confusion_matrices.csv`.
- **Phát hiện / vấn đề:**
  - `train.py` cũ tự chia train/test từ `hanoi_clean.csv`, nên tập test khác với tập dùng cho EDA và K-means. Ngưỡng phân khúc cũng khác (8,5/15,79 tỷ so với 8,45/15,5 tỷ).
  - CV trên mẫu 10.000 dòng chọn XGBoost, nhưng khi học trên toàn bộ train thì Random Forest tốt hơn hẳn trên test (MAE 3,42 so với 4,20 tỷ).
  - File Random Forest nặng ~300 MB.
- **Quyết định:** (đã thử trên train/test chung trước khi chọn)
  - Dùng `load_split()`, nhãn `price_class` và `FEATURE_COLS` của `features.py`, thêm `ward_name`: MAE của RF giảm từ 3,73 xuống 3,41 tỷ.
  - Học hồi quy trên ln(giá) qua `TransformedTargetRegressor`: Linear Regression R² từ 0,57 lên 0,77, RF gần như không đổi; `predict()` vẫn trả về tỷ VNĐ.
  - Giữ MultinomialNB (F1 0,50, tốt hơn GaussianNB 0,30), giữ ID3 không giới hạn độ sâu (tốt hơn khi giới hạn 10/15/20).
  - Mặc định 5-fold CV trên toàn bộ train.
  - Lưu mô hình dạng dict `{pipeline, features, target, model_name}`, nén `compress=3`.
- **Kết quả:**
  - CV chọn **Random Forest** (test MAE 3,42 tỷ, RMSE 8,80, R² 0,866) và **ID3** (test Accuracy 0,777, F1 0,776).
  - File RF còn 93 MB. App chạy lại không lỗi; căn Mê Linh 500 m² từ 209 giảm còn 109 triệu/m².
  - Cần báo TV3 xem lại trước khi gộp vào `dev`.

## 28/11 – Ảnh giao diện, tổng quan tài liệu, viết Chương 2.1, Chương 6, TLTK
- **Làm gì:** chụp 4 ảnh giao diện app (`reports/figures/07_app_*.png`) và vẽ sơ đồ kiến trúc (`07_kien_truc_app.png`); tìm và xác minh bài báo (`docs/tong_quan_tai_lieu.md`); viết `docs/BaoCao_TV4_Chuong2-6_TLTK.docx` gồm mục 2.1, Chương 6 và TLTK (18 tài liệu, IEEE).
- **Phát hiện / vấn đề:**
  - Trên toàn bộ tập test, sai số tương đối trung vị của giá dự đoán là 12,1%. Xếp phân khúc theo giá dự đoán của RF đúng 79,4%, cao hơn ID3 (77,7%).
  - Căn ở P. Cửa Nam, Q. Hoàn Kiếm bị dự đoán thấp 44,4% (11,78 so với 21,2 tỷ) → đưa vào báo cáo làm ví dụ hạn chế (thiếu vị trí chi tiết).
  - ID3 không giới hạn độ sâu nên xác suất phân khúc gần như luôn là 0% hoặc 100%.
- **Quyết định:**
  - Chọn 5 bài: 3 bài Việt Nam (Tran 2025 – Hà Nội; Ha 2025 – có số liệu riêng Hà Nội; Tran 2024 – KSE, TP.HCM) và 2 bài quốc tế (Park & Bae 2015 – phân lớp; Ho 2021 – RF/GBM). Mọi trích dẫn đối chiếu Crossref; chỉ ghi số liệu đã thấy trong bài hoặc tóm tắt.
  - App: bỏ emoji ở tiêu đề, xác suất phân khúc hiển thị theo thứ tự Thấp → Cao, tên cột kết quả bằng tiếng Việt.
- **Kết quả:** file Word đã sẵn sàng để TV1 ghép. Còn chờ bổ sung: trang cuối bài [1], năm của bài giảng.

## 28/11 – Gộp các nhánh vào `dev`, cập nhật app và báo cáo theo mô hình mới của TV3
- **Làm gì:** gộp `app` (đã gồm `eda`) và `model` (TV3, commit `8a2bdfa`, `9cc365b`) vào `dev`; chạy lại notebook 04–05; cập nhật app, README, ảnh giao diện, sơ đồ và báo cáo Chương 2.1, 6.
- **Phát hiện / vấn đề:**
  - TV3 đã tự viết lại `train.py` theo `features.py` → xung đột với commit `b6f2790` ở `train.py`, notebook 04–05, `results.csv`, `confusion_matrices.csv`.
  - Bản của TV3 chạy CV trên mẫu 10.000 dòng nên chọn XGBoost (test MAE 4,28) dù Random Forest tốt hơn (3,73); lưu mô hình không nén (~300 MB).
- **Quyết định:**
  - Giải xung đột bằng bản của TV3 (chủ file, bám `FEATURE_COLS` chung, có biểu đồ 04_*, 05_*); bỏ `ward_name` của mình.
  - Sửa nhỏ trên bản của TV3: CV mặc định trên toàn bộ train; lưu mô hình dạng dict `{pipeline, features, target, model_name}`, `compress=3`.
  - App chỉ hiện ô chọn phường khi mô hình có dùng `ward_name`.
- **Kết quả:**
  - CV chọn **Random Forest** (test MAE 3,726 tỷ, RMSE 9,126, R² 0,856) và **KNN** (CV F1 0,748, sát ID3 0,747; test accuracy 0,756).
  - Toàn bộ test: sai số tương đối trung vị 14,4%; phân khúc theo giá dự đoán đúng 77,3%.
  - Báo cáo, ảnh `07_*`, README đã cập nhật theo số liệu mới.

## 28/11 – Bộ test tự động (`tests/`, pytest)
- **Làm gì:** viết 65 test, chia 4 nhóm:
  - dữ liệu (`test_data.py`);
  - các hàm của `features.py` (`test_features.py`);
  - huấn luyện thử `train.py` trên 3.000/800 dòng, ghi ra thư mục tạm (`test_train.py`);
  - app (`test_app.py`): hàm xử lý, giao diện bằng `streamlit.testing`, cả chế độ chưa có mô hình.
- **Phát hiện / vấn đề:**
  - **4.012 tin trùng mọi thuộc tính, chỉ khác tiêu đề** (cùng căn đăng lại; 10.865 nếu bỏ qua ngày đăng). Hệ quả: 6,3% tập test có bản sao trong train. Bỏ các căn này thì RF MAE tăng từ 3,73 lên 3,86 tỷ, KNN accuracy giảm từ 0,756 xuống 0,747.
  - 1 dòng giá/m² lệch 0,02 do làm tròn, không đáng kể.
- **Quyết định:** không tự sửa dữ liệu (phần của TV1); đánh dấu test trùng lặp là `xfail(strict=True)`, khi TV1 sửa xong test sẽ báo để gỡ dấu. Thêm `pytest` vào `requirements.txt`, hướng dẫn chạy test vào README.
- **Kết quả:** `pytest`: 64 đạt, 1 xfail, khoảng 22 giây; `pytest -m "not slow"`: khoảng 9 giây.

## 28/11 – Gộp `origin/dev` vào `app`, sửa test, cập nhật Chương 6 và README theo mô hình chốt của TV3
- **Làm gì:** gộp `origin/dev` (TV1 đã gộp `model`, TV3 chốt `train.py` ở commit `de8c637`) vào `app`; sửa `tests/test_train.py` theo API mới; huấn luyện lại mô hình trên máy; chụp lại 4 ảnh `07_app_*`, thêm phường/xã vào sơ đồ `07_kien_truc_app.png`; cập nhật Chương 6, 1 dòng bảng mục 2.1, TLTK và README.
- **Phát hiện / vấn đề:**
  - Xung đột ở `train.py`, notebook 04–05, `results.csv`, `confusion_matrices.csv`, 6 biểu đồ 04, 05.
  - 6 test hỏng: test gọi `train.load_split`, `_validate_split`, `_cv_sample` theo bản cũ; 1 test hỏng vì mô hình trên máy là bản cũ (KNN).
  - Chạy lại `train.py` trên máy này cho kết quả lệch ở chữ số thập phân thứ 4–5 so với `results.csv` của TV3 (ví dụ XGBoost test MAE 4,199 so với 4,202); mô hình được chọn không đổi.
- **Quyết định:**
  - Giải xung đột bằng bản `origin/dev` (TV3 là chủ file, TV1 đã gộp); không sửa `train.py`.
  - Test: `_load_split(max_rows)` thay `load_split`, `_cv_sample(..., stratify=...)`; bỏ test `_validate_split` (hàm đã bỏ), thay bằng test `_load_split` báo lỗi khi thiếu cột và kiểm tra `max_rows`.
  - Giữ `results.csv` và biểu đồ 04, 05 của TV3, chỉ dùng mô hình vừa huấn luyện cho app và ảnh.
  - Báo cáo: trích dẫn ID3 bằng Quinlan, chuyển lên [9]; Cover & Hart thành [10]; các tài liệu sau lùi một số.
- **Kết quả:**
  - Mô hình: **Random Forest** (test MAE 3,415 tỷ, RMSE 8,804, R² 0,866) và **ID3** (CV F1 0,770; test accuracy 0,777, F1 0,776).
  - Toàn bộ test: sai số tương đối trung vị 12,1%; phân khúc theo giá dự đoán đúng 79,4%. Căn ở Cửa Nam vẫn bị dự đoán thấp 44,4% (phường chỉ có 35 tin train).
  - `pytest`: 65 đạt, 1 xfail (tin trùng, chờ TV1).
