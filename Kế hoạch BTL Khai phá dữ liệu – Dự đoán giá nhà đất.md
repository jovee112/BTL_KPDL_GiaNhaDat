# Kế hoạch BTL Khai phá dữ liệu – Dự đoán giá nhà đất

Nov 26, 2026 · @Phong

## Giả định và phạm vi

Nhóm (4 thành viên) xây dựng mô hình dự đoán giá nhà riêng tại Hà Nội từ dữ liệu tin đăng có sẵn, làm bằng Python và có web demo Streamlit, trong 3 ngày (27–29/11/2026).

- **Bài toán chính:** hồi quy, dự đoán giá (tỷ VNĐ) từ diện tích, số tầng, số phòng, mặt tiền, đường vào, quận/huyện…
- **Bài toán phụ (bám bài giảng):** rời rạc hóa giá thành 3 phân khúc (Thấp / Trung bình / Cao) để phân lớp bằng ID3/C4.5, Naive Bayes, KNN; phân cụm K-means để tìm nhóm nhà tương đồng.
- **Phạm vi dữ liệu:** chỉ Hà Nội, chỉ loại "nhà riêng" để dữ liệu đồng nhất; có thể mở rộng sang chung cư nếu kịp.
- **Giả định cần nhóm xác nhận:** hạn nộp là cuối ngày 29/11; thầy chấp nhận nộp mã nguồn Python + báo cáo Word theo mẫu của khoa; tên 4 thành viên điền vào bảng phân công.

## Yêu cầu

Yêu cầu lấy từ hướng dẫn "Thực hành BTL" của thầy (quy trình nghiên cứu 7 bước) và hai bài tham khảo.

| Mã | Yêu cầu | Mức |
| --- | --- | --- |
| R1 | Xác định vấn đề, lý do chọn đề tài, mục tiêu | Bắt buộc |
| R2 | Tổng quan tài liệu: 3–5 bài báo/công trình về dự đoán giá nhà (Google Scholar) | Bắt buộc |
| R3 | Đặt giả thuyết nghiên cứu (vd: diện tích, quận, mặt tiền ảnh hưởng mạnh nhất đến giá) | Bắt buộc |
| R4 | Thu thập và mô tả dữ liệu thô (nguồn, số bản ghi, ý nghĩa thuộc tính) | Bắt buộc |
| R5 | Tiền xử lý: làm sạch, xử lý thiếu, nhiễu/ngoại lai, không nhất quán, biến đổi, rời rạc hóa | Bắt buộc |
| R6 | Phân tích khám phá (EDA) có biểu đồ, tương quan | Bắt buộc |
| R7 | Chia train/test, huấn luyện và so sánh nhiều mô hình | Bắt buộc |
| R8 | Đánh giá: MAE, RMSE, R² cho hồi quy; Accuracy, Precision, Recall, F1, ma trận nhầm lẫn cho phân lớp; cross-validation | Bắt buộc |
| R9 | Kiểm định giả thuyết, lý giải kết quả, kết luận và hạn chế | Bắt buộc |
| R10 | Báo cáo theo cấu trúc Mở đầu – Nội dung – Kết luận – Tài liệu tham khảo (IEEE) | Bắt buộc |
| R11 | Web demo Streamlit: nhập thông tin nhà, trả về giá và phân khúc dự đoán | Điểm cộng |
| R12 | Phân cụm K-means để phân khúc thị trường | Điểm cộng |
| R13 | Minh họa một bước trên Weka (như bài thực hành) | Điểm cộng |

Câu hỏi nên gửi thầy: có bắt buộc dùng Weka không, và báo cáo có giới hạn số trang không.

## Dữ liệu

Đề xuất dùng bộ [tinixai/vietnam-real-estates](https://huggingface.co/datasets/tinixai/vietnam-real-estates) trên Hugging Face: tin đăng BĐS Việt Nam từ 06/2025 đến 03/2026, mới và đủ lớn. Tổng cộng 3.500.744 dòng, 19 cột, file Parquet chia 10 phần (1,67 GB). Giấy phép CC BY-NC 4.0, cho phép dùng cho học tập.

- **Các cột dùng được:** `price`, `area`, `floor_count`, `frontage_width`, `house_depth`, `road_width`, `bedroom_count`, `bathroom_count`, `house_direction`, `balcony_direction`, `property_type_name`, `province_name`, `district_name`, `ward_name`, `published_at`.
- **Cách lấy:** tải 1–2 phần Parquet, lọc `province_name` = Hà Nội và loại nhà riêng, lưu ra `data/raw/hanoi_house.csv`. Mục tiêu 20.000–100.000 bản ghi.
- **Rủi ro đã thấy:** cột giá và diện tích có giá trị cực đoan (diện tích tới 82 triệu m², giá bằng 0), nhiều cột thiếu. Đây lại là chất liệu tốt cho phần tiền xử lý.
- **Dự phòng:** tìm "Vietnam housing" trên Kaggle; hoặc bộ [QuangHoDev/go-vap-data](https://huggingface.co/datasets/QuangHoDev/go-vap-data/blob/main/README.md) (4.359 tin ở Gò Vấp, đã có cột `price_bucket`).

Trước trưa ngày 1, người phụ trách dữ liệu phải kiểm tra tên giá trị thật của cột loại nhà và đơn vị của cột `price`, rồi chốt bộ dữ liệu.

## Phương pháp và công nghệ

Quy trình gồm 7 bước, mỗi bước ra một file kết quả để bước sau dùng.

1. **Thu thập:** tải Parquet, lọc Hà Nội + nhà riêng, lưu `data/raw/`.
2. **Tiền xử lý:**
   - Chuẩn hóa đơn vị giá về tỷ VNĐ, bỏ trùng lặp, bỏ giá bằng 0.
   - Loại ngoại lai bằng IQR trên giá/m² theo từng quận.
   - Điền thiếu: trung vị cho cột số, mode cho cột phân loại; cột thiếu trên 60% thì bỏ.
   - Chuẩn hóa tên quận/hướng (viết hoa, dấu).
3. **Biến đổi:**
   - Tạo `price_per_m2` và `log_price`.
   - Mã hóa quận bằng one-hot (hoặc target encoding).
   - Chuẩn hóa StandardScaler cho KNN và K-means.
   - Rời rạc hóa giá thành 3 lớp bằng phân vị 33%/66% (độ sâu bằng nhau, theo bài giảng Rời rạc hóa).
4. **EDA:** phân phối giá, giá/m² theo quận, ma trận tương quan, scatter diện tích–giá.
5. **Khai phá:**
   - **Hồi quy:** Linear Regression (mốc so sánh), Decision Tree, Random Forest, XGBoost.
   - **Phân lớp phân khúc:** ID3 (DecisionTreeClassifier, `criterion="entropy"`), Naive Bayes, KNN.
   - **Phân cụm:** K-means, chọn k bằng elbow + silhouette, đặt tên và mô tả từng cụm.
6. **Đánh giá:**
   - Chia train/test 80/20 (cố định `random_state`) + 5-fold cross-validation.
   - Hồi quy: MAE, RMSE, R². Phân lớp: Accuracy, Precision, Recall, F1, ma trận nhầm lẫn.
   - Kiểm định giả thuyết: ANOVA/Kruskal-Wallis giá/m² giữa các quận, tương quan Pearson/Spearman diện tích–giá, độ quan trọng thuộc tính từ Random Forest.
7. **Biểu diễn tri thức:** lưu mô hình tốt nhất bằng `joblib`, làm app Streamlit nhập thông tin nhà → trả giá dự đoán + phân khúc + cụm.

**Công nghệ:** Python 3.11, pandas, pyarrow, numpy, matplotlib, seaborn, scikit-learn, xgboost, scipy, joblib, streamlit; Jupyter cho khám phá, `src/` cho code cuối; Git/GitHub để làm chung.

## Cấu trúc thư mục

Mỗi thành viên sở hữu một nhóm file riêng nên ít khi sửa trùng nhau trên Git.

```text
BTL_KPDL_GiaNhaDat/
├── README.md
├── requirements.txt
├── .gitignore              # venv/, __pycache__/, data/raw/, *.parquet, .ipynb_checkpoints/
├── data/
│   ├── raw/                # dữ liệu gốc (không đẩy lên Git)
│   └── processed/          # hanoi_clean.csv, train.csv, test.csv
├── notebooks/
│   ├── 01_thu_thap.ipynb
│   ├── 02_tien_xu_ly.ipynb
│   ├── 03_eda.ipynb
│   ├── 04_hoi_quy.ipynb
│   ├── 05_phan_lop.ipynb
│   └── 06_phan_cum.ipynb
├── src/
│   ├── load_data.py        # tải + lọc Hà Nội
│   ├── preprocess.py       # hàm làm sạch dùng chung
│   ├── features.py         # biến đổi, rời rạc hóa
│   └── train.py            # huấn luyện + lưu mô hình
├── models/                 # *.joblib
├── reports/
│   ├── figures/            # ảnh biểu đồ đưa vào báo cáo
│   └── results.csv         # bảng so sánh mô hình
├── app/
│   └── app.py              # Streamlit demo
└── docs/
    └── BaoCao_BTL_KPDL.docx
```

## Phân công

Chia theo luồng dữ liệu: mỗi người làm một đoạn code và viết luôn phần báo cáo tương ứng. Điền tên thành viên vào cột đầu.

| Thành viên | Vai trò | Code phụ trách | Phần báo cáo |
| --- | --- | --- | --- |
| Hà Tuấn Phong | Dữ liệu + tích hợp | `load_data.py`, `preprocess.py`, notebook 01–02; tạo repo, ghép code cuối | Chương 1 (mô tả bài toán), mục thu thập + tiền xử lý; ghép và trình bày báo cáo |
| Dương Hồng Phúc | EDA + biến đổi + phân cụm | `features.py`, notebook 03 và 06 (K-means) | Phân tích dữ liệu, biến đổi, giả thuyết + kiểm định, phân cụm |
| Hoàng Việt Trung | Mô hình hồi quy + phân lớp | `train.py`, notebook 04–05, `reports/results.csv` | Cơ sở lý thuyết thuật toán, kết quả và so sánh mô hình |
| Nguyễn Lại Trung Cần | Web demo + tài liệu | `app/app.py`, `README.md`, `requirements.txt` | Tổng quan tài liệu (3–5 bài báo), chương triển khai ứng dụng, kết luận, TLTK theo IEEE |

Phụ thuộc chính: TV2, TV3 chờ file `hanoi_clean.csv` của TV1; TV4 chờ file mô hình `.joblib` của TV3. Trong lúc chờ, TV2–TV4 làm trên một mẫu 5.000 dòng TV1 chia sẻ sớm, và cả nhóm thống nhất trước tên cột sau khi làm sạch.

## Timeline 3 ngày

Code xong trưa ngày 2, chiều ngày 2 đến ngày 3 dành cho báo cáo và kiểm tra (khoảng 40% thời gian).

| Thời điểm | Công việc | Người | Kết quả cần có |
| --- | --- | --- | --- |
| Tối 26/11 | Chốt kế hoạch, phân công; tạo repo GitHub và khung thư mục | TV1 | Repo có khung, cả nhóm clone được |
| 27/11 sáng | Tải dữ liệu, lọc Hà Nội, chia sẻ mẫu 5.000 dòng | TV1 | `data/raw/`, file mẫu |
| 27/11 sáng | Tìm 3–5 bài báo trên Google Scholar, ghi tóm tắt | TV4 | Danh sách bài + tóm tắt |
| 27/11 sáng | Đọc lại bài giảng ID3, NB, KNN, K-means; viết khung code thử trên mẫu | TV2, TV3 | Notebook chạy được trên mẫu |
| 27/11 chiều | Làm sạch toàn bộ dữ liệu | TV1 | `hanoi_clean.csv` + nhật ký các bước xử lý |
| 27/11 chiều | Khung giao diện Streamlit với mô hình giả | TV4 | `app.py` chạy được |
| 27/11 tối | EDA, biến đổi, rời rạc hóa; chia train/test | TV2 | Biểu đồ trong `reports/figures/`, `train.csv`, `test.csv` |
| 28/11 sáng | Huấn luyện + so sánh mô hình hồi quy và phân lớp | TV3 | `results.csv`, mô hình tốt nhất `.joblib` |
| 28/11 sáng | K-means + kiểm định giả thuyết | TV2 | Mô tả cụm, kết quả kiểm định |
| 28/11 chiều | Gắn mô hình thật vào app; chụp ảnh giao diện | TV4 | Demo chạy trên máy cả nhóm |
| 28/11 chiều–tối | Viết phần báo cáo của mình theo dàn ý | Cả nhóm | Bản nháp từng chương |
| 29/11 sáng | Ghép báo cáo, đánh số hình/bảng, mục lục, TLTK IEEE | TV1, TV4 | Báo cáo đầy đủ |
| 29/11 chiều | Đọc chéo, chạy lại toàn bộ code từ đầu, sửa lỗi | Cả nhóm | Code + báo cáo khớp số liệu |
| 29/11 tối | Nén thư mục, nộp | TV1 | Đã nộp |

## Dàn ý báo cáo

Dàn ý bám quy trình 7 bước của thầy và cấu trúc Mở đầu – Nội dung – Kết luận – TLTK; người viết ghi trong ngoặc.

1. **Bìa, Lời cảm ơn, Mục lục, Danh mục hình/bảng** (TV1)
2. **Chương 1. Mô tả bài toán** (TV1)
   - Lý do chọn đề tài, mục tiêu, phạm vi
   - Quy trình KDD áp dụng cho bài
3. **Chương 2. Tổng quan tài liệu và cơ sở lý thuyết** (TV4, TV3)
   - Các nghiên cứu dự đoán giá nhà đã có (TV4)
   - Lý thuyết: hồi quy tuyến tính, cây quyết định/Random Forest, ID3, Naive Bayes, KNN, K-means (TV3)
4. **Chương 3. Giả thuyết và thiết kế nghiên cứu** (TV2)
   - Các giả thuyết H1–H3, cách kiểm định, chỉ số đánh giá
5. **Chương 4. Thu thập và tiền xử lý dữ liệu** (TV1, TV2)
   - Nguồn, mô tả thuộc tính, thống kê dữ liệu thô
   - Làm sạch: thiếu, nhiễu/ngoại lai, không nhất quán (kèm số dòng trước/sau)
   - Biến đổi, rời rạc hóa, chia train/test
   - Phân tích khám phá (EDA)
6. **Chương 5. Khai phá dữ liệu và kết quả** (TV3, TV2)
   - Hồi quy: bảng so sánh MAE/RMSE/R², độ quan trọng thuộc tính
   - Phân lớp phân khúc: bảng so sánh, ma trận nhầm lẫn, cây ID3
   - Phân cụm K-means: số cụm, đặc trưng từng cụm
   - Kết quả kiểm định giả thuyết
7. **Chương 6. Triển khai ứng dụng** (TV4)
   - Kiến trúc app, giao diện, ví dụ dự đoán
8. **Kết luận** (TV1): kết quả đạt được, hạn chế, hướng phát triển
9. **Tài liệu tham khảo** theo chuẩn IEEE (TV4)

## Bước tiếp theo

- [x] Điền tên 4 thành viên vào bảng Phân công và xác nhận hạn nộp
- [ ] TV1 tạo repo GitHub theo cấu trúc thư mục ở trên và mời cả nhóm
- [ ] TV1 tải thử 1 phần Parquet, kiểm tra cột loại nhà và đơn vị giá, rồi chốt bộ dữ liệu

## Nguồn

- [tinixai/vietnam-real-estates – Hugging Face](https://huggingface.co/datasets/tinixai/vietnam-real-estates)
- [QuangHoDev/go-vap-data – Hugging Face](https://huggingface.co/datasets/QuangHoDev/go-vap-data/blob/main/README.md)
- Hướng dẫn "Thực hành BTL" và bài giảng Khai phá dữ liệu, TS. Trần Mạnh Tuấn
