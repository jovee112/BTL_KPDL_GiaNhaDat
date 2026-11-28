# Nhật ký công việc – TV3 Hoàng Việt Trung

**Vai trò:** Hồi quy + phân lớp
**Phụ trách:** `src/train.py`, notebook 04–05, `reports/results.csv`

<!--
Ghi ngắn 3–5 dòng sau mỗi việc nhỏ. Mục mới nhất ở cuối file.

## dd/mm – Tên việc
- **Làm gì:**
- **Phát hiện / vấn đề:**
- **Quyết định:** (và lý do, phương án đã thử rồi bỏ nếu có)
- **Kết quả:** file, số liệu, commit
-->

## 27/11 – Dựng và chạy thử pipeline mô hình
- **Làm gì:** tạo `src/train.py` và notebook 04–05; chạy hồi quy Linear Regression, Decision Tree, Random Forest, XGBoost và phân lớp ID3, Naive Bayes, KNN từ `data/processed/hanoi_clean.csv`.
- **Phát hiện / vấn đề:** workspace chưa có thư viện trong `requirements.txt`; dữ liệu sạch có 101.842 dòng. Không đưa `name` và `price_per_m2` vào đặc trưng để tránh rò rỉ.
- **Quyết định:** chạy prototype trên 5.000 dòng sạch (80/20; 5-fold CV trên 4.000 dòng train), chia ngưỡng phân lớp theo phân vị train; chọn mô hình bằng CV, không chọn theo tập test.
- **Kết quả:** đã chạy đủ 7 mô hình; `reports/results.csv` và `reports/confusion_matrices.csv` được sinh, hai pipeline tốt nhất lưu cục bộ trong `models/` (không đưa `.joblib` lên Git). CV MAE thấp nhất là Random Forest (4,872 tỷ); weighted F1 CV cao nhất là ID3 (0,662). Đã kiểm tra hai mô hình nạp lại và dự đoán được.

## 28/11 – Huấn luyện chính thức theo split TV2
- **Làm gì:** sửa `src/train.py` và chạy notebook 04–05 trên toàn bộ `train.csv`/`test.csv` qua `features.load_split()`, dùng đúng `FEATURE_COLS`, preprocessor và `price_class` của TV2; fit đủ 81.473 dòng train, đánh giá đủ 20.369 dòng test.
- **Phát hiện / vấn đề:** kết quả prototype 5.000 dòng và ngưỡng tự tính không khớp thiết kế chung; ngưỡng đúng trong `price_class_thresholds.csv` là 8,45 và 15,50 tỷ. Model `.joblib` không được Git theo `.gitignore`.
- **Quyết định:** hồi quy học log giá nhưng dự đoán/đánh giá trả về tỷ VNĐ; phân lớp lấy nhãn có sẵn từ split. Chọn model theo 5-fold CV trên mẫu phân tầng 10.000 dòng train (fit cuối vẫn dùng toàn bộ train), không chọn theo test.
- **Kết quả:** sinh lại `reports/results.csv`, `reports/confusion_matrices.csv`, 6 biểu đồ `reports/figures/04_*.png` và `05_*.png`; notebook 04–05 đã chạy và lưu output. XGBoost có CV MAE 4,419 tỷ, test MAE 4,279 tỷ / RMSE 10,343 tỷ / R² 0,815; Random Forest có test MAE thấp nhất 3,726 tỷ và R² 0,856. KNN có CV weighted F1 0,698, test Accuracy 0,757 / weighted F1 0,755. Hai model tốt nhất đã lưu cục bộ; sau khi tích hợp nhánh TV3, TV4 có thể lấy model từ thư mục `models/` hoặc chạy `python src/train.py --task all` để tạo lại.

## 28/11 – Đối chiếu bài giảng cho mô hình TV3
- **Làm gì:** trích xuất và rà soát nội dung 13 PDF bài giảng trong `D:\BTL KPDL`; dùng `pypdf` đọc văn bản, render và kiểm tra trực quan các slide KNN dạng ảnh. Đối chiếu với `src/train.py`, split TV2 và các bảng/biểu đồ kết quả.
- **Phát hiện / vấn đề:** một số slide KNN không có lớp văn bản; Random Forest tốt nhất trên test nhưng XGBoost được chọn theo CV MAE; ID3 dùng cây entropy của scikit-learn và Naive Bayes hiện dùng `MultinomialNB`.
- **Quyết định:** giữ nguyên cách chọn mô hình theo CV, không chọn theo kết quả test; khi diễn giải cần phân biệt cây entropy của scikit-learn với ID3 nguyên bản và lưu ý giả định của `MultinomialNB`.

## 28/11 – Hoàn tất pipeline TV4 và biểu đồ
- **Làm gì:** giữ `src/train.py` và notebook 04–05 theo bản TV4; khôi phục hai hàm vẽ từ commit `9cc365b`, gọi chúng trong `run_experiments`, thêm ô hiển thị bốn biểu đồ hồi quy và hai biểu đồ phân lớp; chạy lại pipeline và cả hai notebook.
- **Phát hiện / vấn đề:** KNN bị thiếu bộ nhớ khi dự đoán toàn bộ test vì scikit-learn mặc định tạo khối khoảng cách quá lớn.
- **Quyết định:** giới hạn bộ nhớ khối tính khoảng cách ở 64 MiB bằng `sklearn.config_context`; chạy CV KNN và dự đoán test đủ dữ liệu thành công, không giảm cỡ mẫu.
- **Kết quả:** CV 5-fold trên đủ 81.473 dòng train, đánh giá đủ 20.369 dòng test; có đủ 7 mô hình, 6 biểu đồ, ma trận nhầm lẫn và hai model `.joblib`. Random Forest có test MAE 3,415 tỷ; KNN có test Accuracy 0,770 và weighted F1 0,769. Hai notebook hợp lệ, đã chạy và có đủ 6 ảnh. Chưa commit; TV3 sẽ tự thao tác Git Bash.
