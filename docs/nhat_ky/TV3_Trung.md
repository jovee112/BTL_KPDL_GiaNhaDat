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
