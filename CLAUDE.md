# CLAUDE.md – BTL Khai phá dữ liệu: Dự đoán giá nhà đất Hà Nội

## Cách làm việc với người dùng
- Luôn trả lời bằng **tiếng Việt**, rõ ràng, đúng trọng tâm.
- Chỉ làm đúng việc được yêu cầu, không tự ý sửa phần khác.
- Người dùng là sinh viên năm 4 CNTT, trưởng nhóm (TV1).

## Bối cảnh
- Bài tập lớn môn Khai phá dữ liệu, GV: TS. Trần Mạnh Tuấn, Trường ĐH Thủy Lợi.
- Nhóm 4 người, làm trong 3 ngày 27–29/11/2026, nộp cuối ngày 29/11.
- Báo cáo viết bằng tiếng Việt, theo quy trình nghiên cứu 7 bước của thầy, trích dẫn IEEE.
- Kế hoạch chi tiết (Claude Doc): https://claude.ai/artifact/A89KhtjSLYd7vgYxw94SiC

## Phân công
| Thành viên | Vai trò | Code phụ trách |
| --- | --- | --- |
| TV1 – Hà Tuấn Phong (trưởng nhóm) | Dữ liệu, tiền xử lý, ghép code | `src/load_data.py`, `src/preprocess.py`, notebook 01–02 |
| TV2 – Dương Hồng Phúc | EDA, biến đổi, phân cụm | `src/features.py`, notebook 03, 06 (K-means) |
| TV3 – Hoàng Việt Trung | Hồi quy + phân lớp | `src/train.py`, notebook 04–05, `reports/results.csv` |
| TV4 – Nguyễn Lại Trung Cần | Web demo, tài liệu | `app/app.py`, README, TLTK |

## Bài toán và phương pháp (đã chốt)
- **Chính – hồi quy:** dự đoán `price_billion` (tỷ VNĐ). Mô hình: Linear Regression (mốc), Decision Tree, Random Forest, XGBoost. Đánh giá MAE, RMSE, R².
- **Phụ – phân lớp phân khúc giá:** rời rạc hóa giá thành 3 lớp Thấp / Trung bình / Cao theo phân vị 33%/66%. Thuật toán trong bài giảng: ID3 (`DecisionTreeClassifier(criterion="entropy")`), Naive Bayes, KNN. Đánh giá Accuracy, Precision, Recall, F1, ma trận nhầm lẫn.
- **Phân cụm:** K-means, chọn k bằng elbow + silhouette.
- **Kiểm định giả thuyết:** ANOVA/Kruskal-Wallis giá/m² giữa quận, tương quan diện tích–giá, độ quan trọng thuộc tính.
- Chia train/test 80/20, 5-fold cross-validation, `random_state=42`.
- Web demo: Streamlit, nhập thông tin nhà → giá + phân khúc + cụm.

## Dữ liệu
- Nguồn: [tinixai/vietnam-real-estates](https://huggingface.co/datasets/tinixai/vietnam-real-estates) (CC BY-NC 4.0), dùng 2 file `shard_0000`, `shard_0001` (tin đăng 06–08/2025).
- Lọc: `province_name == "Hà Nội"` và `property_type_name == "Nhà"` (5 loại: Nhà, Đất, Căn hộ chung cư, Biệt thự/Nhà liền kề, Shophouse).
- Cột `price` trong dữ liệu gốc là chuỗi, đơn vị VNĐ.
- **Đã xong (27/11):** 127.917 tin thô → **101.842 tin sạch** trong `data/processed/hanoi_clean.csv`. Nhật ký từng bước: `reports/preprocess_log.csv`.
- Cột của `hanoi_clean.csv`: `name` (tiêu đề tin), `district_name` (30 quận/huyện cũ), `ward_name`, `area` (m²), `floor_count`, `frontage_width` (m), `bedroom_count`, `bathroom_count`, `published_at`, cờ `*_missing` (1 = giá trị gốc bị thiếu, đã điền trung vị theo quận), `price_billion` (tỷ VNĐ), `price_per_m2` (triệu VNĐ/m²).
- Lưu ý khi làm mô hình: **không dùng `price_per_m2` làm đặc trưng** khi dự đoán giá (rò rỉ nhãn); `name` là văn bản, không đưa thẳng vào mô hình.

## Cấu trúc và quy ước code
```
data/raw/          dữ liệu gốc (KHÔNG đẩy lên GitHub)
data/sample/       mẫu 5.000 dòng
data/processed/    hanoi_clean.csv, train.csv, test.csv
notebooks/         01_thu_thap … 06_phan_cum.ipynb
src/               load_data.py, preprocess.py, features.py, train.py
models/            *.joblib (không đẩy lên GitHub)
reports/figures/   biểu đồ cho báo cáo
app/app.py         Streamlit demo
docs/              báo cáo Word
docs/nhat_ky/      nhật ký công việc, mỗi thành viên một file (TV1_Phong.md …)
```
- Chạy mọi script từ thư mục gốc dự án; đường dẫn tính từ `ROOT` như trong `src/preprocess.py`.
- Môi trường: `.venv` (Python 3.12) đã cài `requirements.txt`; trong VS Code bấm ▷ Run Python File.
- Comment, docstring, tên cột báo cáo bằng tiếng Việt; tên biến/hàm bằng tiếng Anh.
- Ghi CSV với `encoding="utf-8-sig"` để mở bằng Excel không lỗi font.
- Biểu đồ lưu vào `reports/figures/` (PNG, dpi 150), nhãn trục tiếng Việt có đơn vị.
- Git: repo `BTL_KPDL_GiaNhaDat` (Private), commit nhỏ, message tiếng Việt.
  - Phát triển trên nhánh `dev`; chỉ gộp `dev` vào `main` khi dự án đã ổn định, tối ưu. Không push thẳng vào `main`.
  - Mỗi người tạo nhánh riêng từ `dev` (vd `eda`, `model`, `app`), xong thì mở pull request vào `dev`; TV1 duyệt và gộp.
- Nhật ký: xong mỗi việc nhỏ thì thêm một mục vào cuối `docs/nhat_ky/TVx_Ten.md` của người làm (làm gì, phát hiện, quyết định + lý do, kết quả + commit; mẫu ở đầu file). Mỗi người chỉ sửa file của mình để tránh xung đột khi gộp nhánh.

## Tiến độ
- [x] 26/11: kế hoạch, khung thư mục, Git local
- [x] 27/11: TV1 tải + lọc + làm sạch dữ liệu
- [x] 27/11: tạo repo trên GitHub, push `main`, tạo nhánh `dev`
- [x] 27/11: TV1 kiểm tra lại tiền xử lý (bỏ trùng theo giá làm tròn triệu; chỉ nhân giá ×1000 khi tiêu đề xác nhận) → 101.842 tin sạch
- [x] 27/11: TV1 notebook 01–02 + 9 biểu đồ `reports/figures/01_*`, `02_*` + bảng `reports/raw_*.csv`
- [x] 27/11: TV2 `src/features.py`, chia train/test 80/20 (81.473 / 20.369 tin), 3 phân khúc giá (ngưỡng 8,45 / 15,5 tỷ); notebook 03 EDA + kiểm định H1–H4; notebook 06 K-means (k = 4)
- [x] 28/11: TV3 mô hình (`train.py`, notebook 04–05; 5-fold CV trên toàn bộ train, đặc trưng có thêm `ward_name`): chọn **Random Forest** (test MAE 3,415 tỷ, R² 0,866) và **ID3** (test accuracy 0,777, F1 0,776)
- [x] 28/11: TV4 web demo `app/app.py`, bộ test `tests/` (65 đạt, 1 xfail), README, báo cáo mục 2.1 + Chương 6 + TLTK (`docs/BaoCao_TV4_Chuong2-6_TLTK.docx`)
- [x] 28/11: TV1 gộp `eda` (TV2), `model` (TV3), `app` (TV4) vào `dev`; thêm mẫu báo cáo `docs/mau_bao_cao_nhap.md`
- [x] 28/11: **Quyết định về 4.012 tin trùng mọi thuộc tính (chỉ khác tiêu đề, 6,3% tập test có bản sao trong train): giữ nguyên dữ liệu**, không chạy lại pipeline; ghi vào phần Hạn chế của báo cáo (bỏ trùng thì RF MAE 3,73 → 3,86 tỷ). Test tương ứng giữ `xfail` trong `tests/test_data.py`
- [ ] Số liệu báo cáo chỉ lấy từ `reports/*.csv` trên `dev`
- [ ] 29/11 11h: bản nháp các chương theo `docs/mau_bao_cao_nhap.md` (TV1: Chương 1, 4.1–4.3, Kết luận; TV2: Chương 3, 4.4–4.5, 5.3–5.4; TV3: 2.2, 5.1–5.2; TV4 bổ sung trang cuối bài [1] và năm bài giảng trong TLTK)
- [ ] 29/11: ghép báo cáo, đọc chéo, chạy lại toàn bộ code từ bản clone sạch
- [ ] Gộp `dev` vào `main` (hiện `main` còn dữ liệu cũ 101.943 tin, cả nhóm lấy dữ liệu từ `dev`)
- [ ] 29/11 tối: nén thư mục, nộp
