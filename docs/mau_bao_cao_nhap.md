# MẪU BÁO CÁO BẢN NHÁP – DỰ ĐOÁN GIÁ NHÀ ĐẤT HÀ NỘI

> **Cách dùng mẫu này**
> - Mỗi người viết phần có tên mình (ghi trong ngoặc ở mỗi mục), xóa các dòng `[TODO: …]` khi viết xong.
> - Số liệu đã điền sẵn lấy từ các file trong `reports/` trên nhánh `dev` (cập nhật 28/11). **Không dùng số của bản chạy thử cũ.** Nếu chạy lại mà số thay đổi, sửa theo file CSV mới nhất.
> - Hình lấy từ `reports/figures/`, đánh số theo chương: *Hình 4.1, Hình 4.2…*; bảng: *Bảng 5.1…*. Mỗi hình/bảng phải có chú thích và được nhắc đến trong đoạn văn.
> - Trích dẫn IEEE dạng `[1]`, `[2]`, dùng chung danh sách TLTK của Cần; tài liệu mới gửi Cần thêm.
> - Khi chuyển sang Word: dùng style Heading 1 (chương), Heading 2 (mục), Heading 3 (tiểu mục) để tạo mục lục tự động.
> - Hạn nộp bản nháp: **11h sáng 29/11**.

---

## BÌA, LỜI CẢM ƠN, MỤC LỤC, DANH MỤC HÌNH/BẢNG (Phong)

- Trường Đại học Thủy Lợi – Khoa Công nghệ Thông tin
- Học phần: Khai phá dữ liệu – GV hướng dẫn: TS. Trần Mạnh Tuấn
- Đề tài: **Dự đoán giá nhà đất tại Hà Nội bằng các kỹ thuật khai phá dữ liệu**
- Nhóm: Hà Tuấn Phong (trưởng nhóm), Dương Hồng Phúc, Hoàng Việt Trung, Nguyễn Lại Trung Cần
- [TODO: mã sinh viên, lớp, Hà Nội – 11/2026]
- Bảng phân công công việc (đưa vào sau Lời cảm ơn hoặc Phụ lục)

| Thành viên | Công việc | Phần báo cáo |
| --- | --- | --- |
| Hà Tuấn Phong | Thu thập, tiền xử lý dữ liệu, tích hợp, quản lý Git | Ch.1, 4.1–4.3, Kết luận, ghép báo cáo |
| Dương Hồng Phúc | Biến đổi, EDA, kiểm định giả thuyết, K-means | Ch.3, 4.4–4.5, 5.3–5.4 |
| Hoàng Việt Trung | Hồi quy, phân lớp | 2.2, 5.1–5.2 |
| Nguyễn Lại Trung Cần | Web demo, tổng quan tài liệu, kiểm thử | 2.1, Ch.6, TLTK |

---

## CHƯƠNG 1. MÔ TẢ BÀI TOÁN (Phong)

### 1.1. Lý do chọn đề tài
[TODO: thị trường nhà Hà Nội biến động, giá rao bán chênh lệch lớn giữa các quận; người mua/bán thiếu công cụ ước lượng giá khách quan; dữ liệu tin đăng công khai, số lượng lớn.]

### 1.2. Mục tiêu
- **Chính – hồi quy:** dự đoán giá bán (tỷ VNĐ) của một căn nhà riêng từ diện tích, vị trí (quận/phường), số tầng, mặt tiền, số phòng.
- **Phụ – phân lớp:** xếp căn nhà vào 3 phân khúc giá Thấp / Trung bình / Cao.
- **Phân cụm:** tìm các nhóm nhà có đặc điểm tương đồng bằng K-means.
- **Kiểm định:** kiểm tra các giả thuyết về yếu tố ảnh hưởng đến giá (Chương 3).
- **Ứng dụng:** web demo nhập thông tin nhà → giá dự đoán, phân khúc, cụm.

### 1.3. Phạm vi
- Loại bất động sản: **Nhà** (nhà riêng), không gồm căn hộ, đất, biệt thự/liền kề, shophouse.
- Địa bàn: Hà Nội, 30 quận/huyện (theo địa giới cũ).
- Thời gian dữ liệu: tin đăng tháng 06–08/2025.
- Giá trong dữ liệu là **giá rao bán**, không phải giá giao dịch thực tế.

### 1.4. Quy trình thực hiện
[TODO: trình bày quy trình 7 bước của thầy / quy trình KDD áp dụng cho bài: thu thập → tiền xử lý → biến đổi → khai phá (hồi quy, phân lớp, phân cụm) → đánh giá, kiểm định → triển khai. Có thể vẽ 1 sơ đồ.]

---

## CHƯƠNG 2. TỔNG QUAN TÀI LIỆU VÀ CƠ SỞ LÝ THUYẾT

### 2.1. Các nghiên cứu đã có (Cần – đã có trong `docs/BaoCao_TV4_Chuong2-6_TLTK.docx`)
- 2.1.1. Các nghiên cứu tại Việt Nam
- 2.1.2. Các nghiên cứu quốc tế
- 2.1.3. So sánh và nhận xét

### 2.2. Cơ sở lý thuyết (Trung)
Mỗi thuật toán: ý tưởng, công thức chính, ưu/nhược điểm, cách dùng trong bài (tham số).

- 2.2.1. Hồi quy tuyến tính (Linear Regression)
- 2.2.2. Cây quyết định hồi quy (Decision Tree)
- 2.2.3. Random Forest – `n_estimators = 100`
- 2.2.4. XGBoost – `n_estimators = 200`, `max_depth = 6`
- 2.2.5. ID3 – entropy, information gain; trong bài dùng `DecisionTreeClassifier(criterion="entropy")` của scikit-learn (ghi rõ đây là cây theo tiêu chí entropy kiểu ID3, khác ID3 nguyên bản ở chỗ chia nhị phân, chấp nhận thuộc tính liên tục)
- 2.2.6. Naive Bayes – định lý Bayes, giả định độc lập; trong bài dùng `MultinomialNB`
- 2.2.7. K láng giềng gần nhất (KNN) – `k = 5`, trọng số theo khoảng cách
- 2.2.8. K-means – hàm mục tiêu, phương pháp elbow, hệ số silhouette
- 2.2.9. Các chỉ số đánh giá: MAE, RMSE, R²; Accuracy, Precision, Recall, F1; ma trận nhầm lẫn; k-fold cross-validation

[TODO: trích dẫn bài giảng và tài liệu theo IEEE.]

---

## CHƯƠNG 3. GIẢ THUYẾT VÀ THIẾT KẾ NGHIÊN CỨU (Phúc)

### 3.1. Các giả thuyết
| Ký hiệu | Giả thuyết |
| --- | --- |
| H1 | Giá/m² khác nhau có ý nghĩa giữa các quận/huyện |
| H2 | Diện tích tương quan dương với giá nhà |
| H3 | Diện tích, quận/huyện và mặt tiền là các thuộc tính quan trọng nhất khi dự đoán giá |
| H4 | Nhà kinh doanh (CCMN, CHDV, khách sạn, văn phòng, nhà dòng tiền) có giá/m² cao hơn nhà để ở |

### 3.2. Phương pháp kiểm định
[TODO: với mỗi giả thuyết nêu H0/H1, kiểm định dùng và lý do chọn; mức ý nghĩa α = 0,05.]
- H1: ANOVA một yếu tố trên ln(giá/m²) + Kruskal-Wallis (vì phần dư không chuẩn, phương sai không đồng nhất – Levene W = 206,0, p < 0,001)
- H2: Pearson trên ln(diện tích)–ln(giá) + Spearman
- H3: Permutation importance của Random Forest trên tập test
- H4: Mann-Whitney U một phía

### 3.3. Thiết kế thực nghiệm
- Chia train/test 80/20, `random_state = 42`, phân tầng theo 10 nhóm phân vị của giá.
- 5-fold cross-validation trên toàn bộ tập train để chọn mô hình; **không chọn mô hình theo tập test**.
- Ngưỡng phân khúc giá tính trên train rồi áp cho test (tránh rò rỉ nhãn).
- Không dùng `price_per_m2` làm đặc trưng dự đoán giá (rò rỉ nhãn); không đưa thẳng tiêu đề tin vào mô hình.
- Chỉ số: hồi quy – MAE, RMSE, R²; phân lớp – Accuracy, Precision, Recall, F1 (weighted).

---

## CHƯƠNG 4. THU THẬP VÀ TIỀN XỬ LÝ DỮ LIỆU

### 4.1. Nguồn dữ liệu (Phong)
- Bộ dữ liệu *vietnam-real-estates* trên Hugging Face (tinixai), giấy phép CC BY-NC 4.0 [TODO: số TLTK].
- Dùng 2 file `shard_0000`, `shard_0001`; lọc `province_name = "Hà Nội"` và `property_type_name = "Nhà"` → **127.917 tin thô**.
- Hình 4.1: `01_loai_bds_ha_noi.png` – số tin theo loại bất động sản tại Hà Nội.

### 4.2. Mô tả dữ liệu thô (Phong)
Bảng 4.1 – Thuộc tính chính (nguồn: `reports/raw_attributes.csv`)

| Thuộc tính | Ý nghĩa | Kiểu | Thiếu (%) |
| --- | --- | --- | --- |
| name | Tiêu đề tin đăng | văn bản | 0,0 |
| district_name | Quận/huyện | phân loại (30 giá trị) | 0,0 |
| ward_name | Phường/xã | phân loại (357 giá trị) | 10,7 |
| price | Giá rao bán (VNĐ, dạng chuỗi) | chuỗi | 2,4 |
| area | Diện tích (m²) | số | 0,0 |
| floor_count | Số tầng | số | 57,6 |
| frontage_width | Mặt tiền (m) | số | 38,6 |
| bedroom_count | Số phòng ngủ | số | 39,7 |
| bathroom_count | Số phòng vệ sinh | số | 46,1 |
| house_depth, road_width, house_direction, balcony_direction, project_name | – | – | 83,9 – 98,5 |
| published_at | Thời điểm đăng | thời gian | 0,0 |

- Giá thô: trung vị 11,5 tỷ, nhưng max 595.000 tỷ (lỗi nhập liệu) → cần làm sạch. Nguồn: `reports/raw_price_area_stats.csv`.
- Hình 4.2: `01_ty_le_thieu_tho.png`; Hình 4.3: `01_phan_bo_gia_dien_tich_tho.png`; Hình 4.4: `01_so_tin_theo_quan_tho.png`.

### 4.3. Làm sạch dữ liệu (Phong)
Bảng 4.2 – Các bước làm sạch (nguồn: `reports/preprocess_log.csv`)

| Bước | Trước | Sau | Bị loại | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| 1. Bỏ tin thiếu giá | 127.917 | 124.881 | 3.036 | |
| 2. Bỏ tin đăng lặp lại | 124.881 | 104.968 | 19.913 | khóa: tiêu đề + giá (làm tròn triệu) + diện tích + quận |
| 3. Sửa giá sai đơn vị (×1000) | 104.968 | 104.968 | 0 | 57 tin có giá trong tiêu đề xác nhận |
| 4a. Bỏ diện tích / giá/m² vô lý | 104.968 | 104.600 | 368 | diện tích 10–1.000 m², giá/m² 20–2.000 tr |
| 4b. Đặt NaN số tầng/mặt tiền/số phòng vô lý | 104.600 | 104.600 | 0 | |
| 5. Bỏ ngoại lai giá/m² (IQR theo quận, k = 1,5) | 104.600 | 101.842 | 2.758 | trên log(giá/m²) |
| 6. Trích số tầng/mặt tiền từ tiêu đề | 101.842 | 101.842 | 0 | thiếu số tầng 60,6% → 25,9%; mặt tiền 38,8% → 36,3% |
| 7. Xử lý thiếu | 101.842 | 101.842 | 0 | bỏ 5 cột thiếu > 60%; điền trung vị theo quận + cờ `*_missing` |
| 8. Chuẩn hóa đơn vị | 101.842 | 101.842 | 0 | giá → tỷ VNĐ, thêm giá/m² (triệu) |

- Kết quả: **101.842 tin sạch** (`data/processed/hanoi_clean.csv`).
- Hình 4.5: `02_so_tin_qua_cac_buoc.png`; Hình 4.6: `02_phan_bo_gia_truoc_sau.png`; Hình 4.7: `02_gia_m2_truoc_sau_iqr.png`; Hình 4.8: `02_nguong_dien_tich_gia_m2.png`; Hình 4.9: `02_ty_le_thieu_truoc_sau.png`.
- [TODO: giải thích lý do từng ngưỡng, ví dụ 1–2 tin lỗi điển hình.]

### 4.4. Biến đổi dữ liệu, rời rạc hóa và chia train/test (Phúc)
- Đặc trưng: ln(diện tích), số tầng, mặt tiền, số phòng ngủ, số phòng vệ sinh, các cờ `*_missing`, cờ `is_commercial` (trích từ tiêu đề; 11.475 tin = 11,3%), quận/huyện (one-hot), phường (chỉ dùng cho mô hình hồi quy/phân lớp).
- Gộp 7 huyện có dưới 30 tin (tổng 77 tin) thành nhóm "Khác".
- Biến mục tiêu hồi quy học trên ln(giá) (giá lệch phải mạnh, skew = 11,13), dự đoán đổi lại về tỷ VNĐ.
- Chia train/test: **81.473 / 20.369** dòng.

Bảng 4.3 – Ngưỡng phân khúc giá (nguồn: `reports/price_class_thresholds.csv`)

| Phân khúc | Khoảng giá (tỷ VNĐ) | Train | Test |
| --- | --- | ---: | ---: |
| Thấp | ≤ 8,45 | 26.908 | 6.760 |
| Trung bình | 8,45 – 15,50 | 26.913 | 6.692 |
| Cao | > 15,50 | 27.652 | 6.917 |

- Hình 4.10: `03_phan_khuc_gia.png`.

### 4.5. Phân tích khám phá dữ liệu – EDA (Phúc)
Bảng 4.4 – Thống kê mô tả sau làm sạch (nguồn: `reports/eda_describe.csv`)

| Thuộc tính | Trung bình | Trung vị | Min | Max |
| --- | ---: | ---: | ---: | ---: |
| Diện tích (m²) | 59,96 | 48 | 10 | 1.000 |
| Số tầng | 5,13 | 5 | 1 | 15 |
| Mặt tiền (m) | 4,88 | 4,5 | 1 | 30 |
| Giá (tỷ VNĐ) | 17,48 | 11,6 | 1,0 | 1.500 |
| Giá/m² (triệu) | 264,47 | 236 | 20 | 2.000 |

- Hình 4.11: `03_phan_bo_thuoc_tinh.png`; Hình 4.12: `03_phan_bo_gia_log.png`; Hình 4.13: `03_gia_m2_theo_quan.png`; Hình 4.14: `03_dien_tich_gia.png`; Hình 4.15: `03_gia_theo_tang_phong.png`; Hình 4.16: `03_tuong_quan.png`; Hình 4.17: `03_gia_m2_theo_thoi_gian.png`; Hình 4.18: `03_nha_kinh_doanh.png`.
- [TODO: nhận xét dưới mỗi hình – điều thấy được và ý nghĩa cho bước mô hình.]

---

## CHƯƠNG 5. KHAI PHÁ DỮ LIỆU VÀ KẾT QUẢ

### 5.1. Hồi quy dự đoán giá (Trung)
Bảng 5.1 – So sánh mô hình hồi quy (nguồn: `reports/results.csv`; CV 5-fold trên 81.473 dòng train, test 20.369 dòng; đơn vị MAE, RMSE: tỷ VNĐ)

| Mô hình | CV MAE | Test MAE | Test RMSE | Test R² |
| --- | ---: | ---: | ---: | ---: |
| Linear Regression (mốc) | 4,412 | 4,367 | 10,992 | 0,791 |
| Decision Tree | 4,257 | 4,028 | 12,365 | 0,736 |
| **Random Forest** | **3,556** | **3,415** | **8,804** | **0,866** |
| XGBoost | 4,264 | 4,202 | 10,454 | 0,811 |

- Mô hình được chọn theo CV MAE: **Random Forest**.
- Hình 5.1: `04_mae.png`; Hình 5.2: `04_rmse.png`; Hình 5.3: `04_r2.png`; Hình 5.4: `04_gia_thuc_te_du_doan.png`.
- [TODO: nhận xét – vì sao RF tốt nhất, RMSE lớn hơn nhiều MAE do sai số lớn ở nhà giá cao; độ quan trọng thuộc tính của mô hình cuối.]

### 5.2. Phân lớp phân khúc giá (Trung)
Bảng 5.2 – So sánh mô hình phân lớp (weighted, nguồn: `reports/results.csv`)

| Mô hình | CV F1 | Test Accuracy | Test F1 |
| --- | ---: | ---: | ---: |
| **ID3** | **0,770** | **0,777** | **0,776** |
| Naive Bayes | 0,537 | 0,546 | 0,537 |
| KNN | 0,762 | 0,770 | 0,769 |

- Mô hình được chọn theo CV F1: **ID3** (KNN xếp thứ hai, chênh lệch nhỏ).
- [TODO: bổ sung Precision, Recall từ `results.csv`.]

Bảng 5.3 – Ma trận nhầm lẫn của ID3 trên tập test (nguồn: `reports/confusion_matrices.csv`)

| Thực tế \ Dự đoán | Thấp | Trung bình | Cao |
| --- | ---: | ---: | ---: |
| Thấp | 5.617 | 969 | 174 |
| Trung bình | 1.150 | 4.442 | 1.100 |
| Cao | 121 | 1.035 | 5.761 |

- Hình 5.5: `05_so_sanh_mo_hinh.png`; Hình 5.6: `05_ma_tran_nham_lan.png`.
- [TODO: nhận xét – lớp Trung bình hay bị nhầm nhất (nằm giữa hai ngưỡng); Naive Bayes yếu vì giả định độc lập và `MultinomialNB` không hợp với đặc trưng liên tục (đã thử GaussianNB, F1 thấp hơn); ID3 không giới hạn độ sâu.]

### 5.3. Phân cụm K-means (Phúc)
- Đặc trưng phân cụm: ln(diện tích), số tầng, mặt tiền, `is_commercial`, mức giá khu vực (trung vị ln giá/m² theo quận, tính trên train). Không dùng giá của chính căn nhà.
- So sánh 2 bộ đặc trưng: Bộ A (không số phòng) silhouette 0,242 > Bộ B 0,207 tại k = 4 → chọn Bộ A.
- Chọn **k = 4** theo elbow và silhouette. Hình 5.7: `06_chon_k.png`.

Bảng 5.4 – Đặc điểm các cụm (nguồn: `reports/cluster_profile.csv`; giá trị trung vị)

| Cụm | Tên | Tỷ lệ tin | Diện tích (m²) | Số tầng | Mặt tiền (m) | Giá (tỷ) | Giá/m² (tr) | Quận phổ biến |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | Nhà nhỏ ngoài trung tâm | 40,4% | 40 | 5 | 4,1 | 7,4 | 193,3 | Long Biên, Hoàng Mai, Hà Đông |
| 1 | Nhà để ở nội thành | 45,2% | 52 | 5 | 4,6 | 15,0 | 276,0 | Cầu Giấy, Đống Đa, Thanh Xuân |
| 2 | Nhà cao tầng kinh doanh / CCMN | 10,6% | 70 | 7 | 4,6 | 17,9 | 256,8 | Đống Đa, Cầu Giấy, Nam Từ Liêm |
| 3 | Nhà diện tích lớn / mặt tiền rộng | 3,9% | 150 | 5 | 10,0 | 47,0 | 340,9 | Tây Hồ, Cầu Giấy, Đống Đa |

- Hình 5.8: `06_tam_cum.png`; Hình 5.9: `06_pca_cum.png`; Hình 5.10: `06_gia_theo_cum.png`.
- [TODO: nhận xét ý nghĩa từng cụm, ứng dụng.]

### 5.4. Kết quả kiểm định giả thuyết (Phúc)
Bảng 5.5 – Kết quả kiểm định (α = 0,05; nguồn: `reports/hypothesis_tests.csv`)

| Giả thuyết | Kiểm định | Thống kê | p-value | Độ lớn ảnh hưởng | Kết luận |
| --- | --- | --- | --- | --- | --- |
| H1 | ANOVA (ln giá/m²) | F = 2.432,6 | < 0,001 | η² = 0,355 | Ủng hộ |
| H1 | Kruskal-Wallis | H = 29.105,7 | < 0,001 | ε² = 0,286 | Ủng hộ |
| H2 | Pearson ln(diện tích) – ln(giá) | r = 0,819 | < 0,001 | r² = 0,671 | Ủng hộ |
| H2 | Spearman | ρ = 0,791 | < 0,001 | – | Ủng hộ |
| H3 | Permutation importance (RF) | Top 3: Diện tích, Quận/huyện, Số tầng | – | – | Ủng hộ một phần |
| H4 | Mann-Whitney U một phía | U = 631.868.652 | < 0,001 | r_rb = 0,219 | Ủng hộ |

- Hình 5.11: `03_do_quan_trong.png` (độ quan trọng thuộc tính, nguồn `reports/feature_importance_rf.csv`).
- Lưu ý: R² = 0,848 ở H3 là của mô hình RF dùng riêng để đo độ quan trọng (học trên log giá, bộ đặc trưng của EDA); kết quả mô hình chính thức là Bảng 5.1 (R² = 0,866). Ghi rõ điều này để tránh hiểu nhầm.
- [TODO: diễn giải từng giả thuyết; H3 – Số tầng vượt Mặt tiền, một phần vì mặt tiền thiếu 36,3% đã điền trung vị.]

---

## CHƯƠNG 6. TRIỂN KHAI ỨNG DỤNG (Cần – đã có, cập nhật số liệu theo Bảng 5.1, 5.2)
- 6.1. Kiến trúc ứng dụng – `07_kien_truc_app.png`
- 6.2. Công nghệ sử dụng
- 6.3. Giao diện – `07_app_ket_qua.png`, `07_app_mo_hinh.png`, `07_app_cac_cum.png`, `07_app_nha_kinh_doanh.png`
- 6.4. Ví dụ dự đoán
- 6.5. Hướng dẫn chạy ứng dụng
- 6.6. Hạn chế và hướng phát triển

> Ảnh `07_*` hiện nằm trên nhánh `app`, sẽ có trên `dev` sau khi gộp.

---

## KẾT LUẬN (Phong)

### Kết quả đạt được
- [TODO: tóm tắt – 101.842 tin sạch; RF dự đoán giá với MAE 3,415 tỷ, R² 0,866; ID3 phân khúc với F1 0,776; 4 cụm nhà có ý nghĩa; H1, H2, H4 được ủng hộ, H3 ủng hộ một phần; web demo chạy được.]

### Hạn chế
- Dữ liệu là giá rao bán, chỉ trong 3 tháng 06–08/2025.
- Còn **4.012 tin trùng mọi thuộc tính, chỉ khác tiêu đề** (cùng căn đăng lại); 6,3% tập test có bản sao trong train. Thử bỏ các tin này: MAE của RF tăng từ 3,73 lên 3,86 tỷ → kết quả hiện tại có thể lạc quan hơn thực tế một chút.
- Nhiều thuộc tính thiếu phải điền trung vị theo quận (số tầng 25,9%, mặt tiền 36,3%, số phòng 40–46%).
- Thiếu thông tin vị trí chi tiết (mặt phố/ngõ, độ rộng ngõ, khoảng cách trung tâm) → sai số lớn với nhà đắt ở trung tâm.
- [TODO: bổ sung.]

### Hướng phát triển
- [TODO: thu thập thêm dữ liệu theo thời gian, thêm tọa độ/khoảng cách, khai thác văn bản tiêu đề, thử mô hình khác, cập nhật mô hình định kỳ.]

---

## TÀI LIỆU THAM KHẢO (Cần – đã có 18 tài liệu, chuẩn IEEE)
- [TODO: bổ sung trang cuối bài [1], năm của bài giảng.]

## PHỤ LỤC (tùy chọn)
- Link repo GitHub, hướng dẫn chạy lại toàn bộ code (theo README).
- Nhật ký công việc từng thành viên (`docs/nhat_ky/`).
