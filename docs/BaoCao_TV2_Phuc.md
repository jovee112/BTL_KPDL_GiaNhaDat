# BÁO CÁO PHẦN THÀNH VIÊN 2 – DƯƠNG HỒNG PHÚC

> **Đề tài:** Dự đoán giá nhà đất tại Hà Nội bằng các kỹ thuật khai phá dữ liệu  
> **Phạm vi biên soạn:** Chương 3 (3.1–3.3), Chương 4 (4.4–4.5), Chương 5 (5.3–5.4) — theo `docs/mau_bao_cao_nhap.md`  
> **Nguồn số liệu:** các bảng kết quả trong `reports/` và biểu đồ trong `reports/figures/` trên nhánh `dev` (tính trên 101.842 tin sạch)  
> **Trích dẫn:** theo danh sách Tài liệu tham khảo chuẩn IEEE của nhóm ([1]–[18])

---

## CHƯƠNG 3. GIẢ THUYẾT VÀ THIẾT KẾ NGHIÊN CỨU

### 3.1. Các giả thuyết nghiên cứu

Xuất phát từ đặc điểm thị trường nhà ở riêng lẻ tại Hà Nội và tổng quan các nghiên cứu đã khảo sát ở Chương 2 [1], [2], [3], nhóm đề xuất bốn giả thuyết nghiên cứu nhằm làm rõ cấu trúc giá bán và định hướng cho việc lựa chọn đặc trưng, xây dựng mô hình khai phá dữ liệu (Bảng 3.1).

*Bảng 3.1. Danh sách các giả thuyết nghiên cứu*

| Ký hiệu | Nội dung giả thuyết | Cơ sở đặt giả thuyết |
| --- | --- | --- |
| **H1** | Giá/m² khác nhau có ý nghĩa thống kê giữa các quận/huyện tại Hà Nội | Mặt bằng giá đất phụ thuộc mạnh vào vị trí, hạ tầng giao thông và khoảng cách tới khu vực trung tâm; các quận lõi (Hoàn Kiếm, Ba Đình, Đống Đa, Cầu Giấy) có mật độ thương mại và tiện ích cao hơn hẳn các huyện ngoại thành. |
| **H2** | Diện tích đất có tương quan dương mạnh với giá bán nhà | Trong giao dịch nhà riêng, tổng giá bán chịu tác động trực tiếp từ quy mô diện tích thửa đất; các nghiên cứu tại Việt Nam đều ghi nhận diện tích là nhân tố cốt lõi [2], [3]. |
| **H3** | Diện tích, quận/huyện và mặt tiền là ba thuộc tính quan trọng nhất khi dự đoán giá bán | Bên cạnh diện tích và vị trí hành chính, chiều rộng mặt tiền quyết định khả năng thông thoáng, đậu xe và giá trị khai thác kinh doanh của nhà phố Hà Nội. |
| **H4** | Nhà có mục đích kinh doanh (chung cư mini, căn hộ dịch vụ, khách sạn, tòa nhà văn phòng, nhà dòng tiền) có giá/m² cao hơn nhà để ở thông thường | Bất động sản khai thác cho thuê thường có chi phí đầu tư xây dựng cao (nhiều tầng, thang máy, nội thất khép kín) và được định giá gắn với dòng tiền cho thuê hằng tháng. |

Trong đó, H1–H3 là ba giả thuyết trọng tâm gắn với yêu cầu bài toán; H4 là giả thuyết bổ sung được đề xuất sau khi khảo sát tiêu đề tin đăng và nhận thấy sự hiện diện đáng kể của phân khúc nhà khai thác dòng tiền trong dữ liệu nhà riêng.

### 3.2. Phương pháp kiểm định

Tất cả các kiểm định thống kê được thực hiện ở mức ý nghĩa **α = 0,05** (tương ứng độ tin cậy 95%). Với cỡ mẫu lớn (n = 101.842 bản ghi), p-value rất dễ nhỏ hơn 0,05 ngay cả khi chênh lệch thực tế nhỏ; vì vậy nhóm luôn báo cáo kèm **hệ số độ lớn ảnh hưởng (effect size)** để đánh giá ý nghĩa thực tiễn.

- **Kiểm định H1 (so sánh giá/m² giữa các quận/huyện):**
  - *Cặp giả thuyết:* H0 — trung bình/phân phối giá/m² là như nhau giữa 24 nhóm quận/huyện (23 quận/huyện có từ 30 tin trở lên và nhóm "Khác"); H1 — tồn tại ít nhất hai quận/huyện có mức giá/m² khác nhau.
  - *Kiểm định sử dụng:* trước khi áp dụng phân tích phương sai một yếu tố (One-way ANOVA) trên biến đã biến đổi logarit `ln(giá/m²)`, nhóm kiểm tra hai giả định cơ bản gồm tính chuẩn của phần dư (kiểm định D'Agostino–Pearson trên mẫu ngẫu nhiên 5.000 tin) và tính đồng nhất phương sai giữa các nhóm (kiểm định Levene theo trung vị). Do dữ liệu thực tế vi phạm cả hai giả định (phần dư không chuẩn, p = 7,50 × 10⁻¹¹; Levene W = 206,0, p < 0,001), nhóm sử dụng song song kiểm định phi tham số **Kruskal-Wallis** [18] trên giá/m² gốc để đảm bảo tính vững của kết luận. Độ lớn ảnh hưởng được đo bằng η² (cho ANOVA) và ε² (cho Kruskal-Wallis).

- **Kiểm định H2 (tương quan diện tích – giá bán):**
  - *Cặp giả thuyết:* H0 — không có tương quan tuyến tính/đơn điệu giữa diện tích và giá bán (r = 0, ρ = 0); H1 — diện tích và giá bán có tương quan khác 0 (kỳ vọng dương).
  - *Kiểm định sử dụng:* hệ số tương quan **Pearson (r)** trên cặp biến đã biến đổi logarit `ln(diện tích)` – `ln(giá)` nhằm đo mức độ quan hệ tuyến tính sau khi giảm lệch phải (kèm hệ số xác định r² và giá trị Pearson gốc để tham khảo), kết hợp với tương quan hạng **Spearman (ρ)** trên dữ liệu gốc để không phụ thuộc giả định phân phối chuẩn và ít nhạy với ngoại lai.

- **Kiểm định H3 (độ quan trọng của thuộc tính):**
  - *Phương pháp:* huấn luyện một mô hình **Random Forest Regressor** [7] độc lập trên tập train (150 cây, `min_samples_leaf = 5`, dự đoán `ln(giá)` với bộ 11 đặc trưng của bước EDA gồm diện tích, số tầng, mặt tiền, phòng ngủ, phòng vệ sinh, 4 cờ thiếu, cờ nhà kinh doanh và quận/huyện), sau đó tính **độ quan trọng hoán vị (permutation importance)** trên mẫu 10.000 bản ghi thuộc tập test (lặp 5 lần, đo mức giảm R² khi xáo trộn ngẫu nhiên từng cột).
  - *Lý do chọn:* khác với độ quan trọng theo độ giảm impurity (MDI) vốn thiên vị các biến liên tục hoặc có nhiều mức giá trị, permutation importance đo trực tiếp tác động của từng thuộc tính lên chất lượng tổng quát hóa trên tập test độc lập. Kết luận "Ủng hộ" nếu top 3 trùng khớp hoàn toàn {Diện tích, Quận/huyện, Mặt tiền}, và "Ủng hộ một phần" nếu chỉ trùng một phần.

- **Kiểm định H4 (so sánh giá/m² giữa nhà kinh doanh và nhà để ở):**
  - *Cặp giả thuyết:* H0 — phân phối giá/m² của nhà kinh doanh không cao hơn nhà để ở; H1 — nhà kinh doanh có giá/m² cao hơn nhà để ở.
  - *Kiểm định sử dụng:* kiểm định phi tham số **Mann-Whitney U một phía** (`alternative = "greater"`), phù hợp với dữ liệu giá/m² lệch phải. Độ lớn ảnh hưởng được đo bằng hệ số tương quan hạng hai chuỗi (rank-biserial correlation) r_rb = 2U / (n₁ · n₂) − 1.

### 3.3. Thiết kế thực nghiệm

Để kết quả đánh giá mô hình khách quan, có thể tái lập và tránh rò rỉ dữ liệu (data leakage), toàn bộ pipeline khai phá dữ liệu được thiết kế thống nhất trên các nguyên tắc sau [15], [16]:

1. **Chia tập huấn luyện và kiểm thử (train/test split):** chia dữ liệu sạch 101.842 tin theo tỷ lệ **80% train (81.473 tin) / 20% test (20.369 tin)** với hạt giống cố định `random_state = 42`. Việc chia áp dụng **phân tầng (stratified split)** theo 10 nhóm phân vị của `ln(giá)` để phân phối biến mục tiêu trên hai tập giống nhau ở mọi dải giá. Tập `train.csv` và `test.csv` được lưu cố định bởi `src/features.py` để dùng chung cho tất cả các bài toán (hồi quy, phân lớp, phân cụm và kiểm định H3).
2. **Kiểm định chéo và nguyên tắc chọn mô hình:** sử dụng **5-fold cross-validation** trên toàn bộ 81.473 bản ghi của tập train (`KFold` cho hồi quy, `StratifiedKFold` cho phân lớp, cùng `random_state = 42`) để so sánh và chọn mô hình tốt nhất (CV MAE nhỏ nhất cho hồi quy, CV weighted F1 lớn nhất cho phân lớp). **Tuyệt đối không dùng tập test để chọn mô hình hay tinh chỉnh tham số**; tập test chỉ được dùng một lần cuối cùng để báo cáo hiệu năng tổng quát hóa.
3. **Ngăn ngừa rò rỉ nhãn (target leakage) và rò rỉ tiền xử lý:**
   - **Không sử dụng `price_per_m2`** làm đặc trưng đầu vào khi dự đoán giá hoặc phân khúc giá, vì cột này được tính trực tiếp từ chính biến mục tiêu `price_billion`.
   - **Không đưa thẳng cột văn bản `name`** vào mô hình dự đoán; chỉ trích xuất tín hiệu có kiểm soát (cờ `is_commercial`) bằng biểu thức chính quy cố định.
   - **Ngưỡng rời rạc hóa phân khúc giá** (phân vị 33% và 66%) và **mức giá khu vực theo quận** (`log_ppm_quan` dùng cho K-means) đều chỉ được tính trên tập train, sau đó ánh xạ sang tập test và ứng dụng web.
   - Các bộ biến đổi (`StandardScaler`, `MinMaxScaler`, `OneHotEncoder`) được đóng gói trong `Pipeline` của scikit-learn [8] để chỉ `fit` trên tập train (và từng fold train trong cross-validation).
4. **Học hồi quy trên thang logarit:** do giá bán lệch phải mạnh (độ lệch skew = 11,13), các mô hình hồi quy được huấn luyện trên `ln(price_billion)` thông qua `TransformedTargetRegressor` rồi biến đổi ngược bằng hàm mũ (`exp`) về đơn vị tỷ VNĐ trước khi tính sai số.
5. **Hệ thống chỉ số đánh giá:**
   - *Bài toán hồi quy:* MAE (tỷ VNĐ), RMSE (tỷ VNĐ) và hệ số xác định R² trên thang giá gốc (tỷ VNĐ).
   - *Bài toán phân lớp phân khúc giá:* Accuracy, Precision, Recall, F1-score (trung bình có trọng số — weighted) và ma trận nhầm lẫn (confusion matrix).
   - *Bài toán phân cụm K-means:* phương pháp khuỷu tay (Elbow dựa trên tổng bình phương khoảng cách nội cụm — inertia), hệ số Silhouette [17] (tính trên mẫu 10.000 tin để tối ưu chi phí tính toán) và kiểm tra độ ổn định của phân bổ cụm trên tập test.

---

## CHƯƠNG 4. THU THẬP VÀ TIỀN XỬ LÝ DỮ LIỆU *(phần TV2: mục 4.4 – 4.5)*

### 4.4. Biến đổi dữ liệu, rời rạc hóa và chia train/test

Sau khi dữ liệu thô được làm sạch còn 101.842 bản ghi ở mục 4.3 (`data/processed/hanoi_clean.csv`), bước biến đổi dữ liệu được cài đặt tập trung trong `src/features.py` nhằm tạo bộ đặc trưng thống nhất, rời rạc hóa biến mục tiêu cho bài toán phân lớp và sinh tập train/test dùng chung.

#### 4.4.1. Các phép biến đổi và tạo đặc trưng

Các phép biến đổi chính được thực hiện gồm:

1. **Gộp các quận/huyện ít tin (`district`):** trong 30 quận/huyện của Hà Nội sau làm sạch, có **7 huyện ngoại thành có dưới 30 tin đăng**, tổng cộng chỉ **77 tin** (chiếm 0,08% tập dữ liệu), cụ thể gồm Thạch Thất (28), Sơn Tây (16), Phúc Thọ (10), Ba Vì (9), Ứng Hòa (8), Mỹ Đức (4) và Phú Xuyên (2). Nếu giữ riêng từng huyện này, phép mã hóa one-hot sẽ sinh ra các cột gần như toàn số 0 và ước lượng thống kê theo huyện không đáng tin cậy. Do đó, 7 huyện trên được gộp thành nhóm `"Khác"`, đưa số nhóm quận/huyện về **24 nhóm** (23 quận/huyện + `"Khác"`). Phép gộp chỉ dựa trên tần suất xuất hiện, không sử dụng giá nên không gây rò rỉ nhãn.
2. **Tạo cờ nhà kinh doanh (`is_commercial`):** khảo sát tiêu đề tin đăng cho thấy loại `"Nhà"` bao gồm cả các bất động sản khai thác thương mại (chung cư mini, căn hộ dịch vụ, khách sạn, nhà nghỉ, tòa nhà văn phòng, nhà có dòng tiền cho thuê hoặc có từ 10 phòng trở lên). Thay vì loại bỏ các bản ghi này (làm giảm kích thước dữ liệu và thay đổi thống kê của bước làm sạch), nhóm tạo biến nhị phân `is_commercial` (0/1) bằng biểu thức chính quy trên tiêu đề, có loại trừ các cụm dễ bắt nhầm (như "gần/cạnh/tựa/sát/view khách sạn" hay "15p ra phố"). Kết quả ghi nhận **11.475 tin (11,3%)** thuộc nhóm nhà kinh doanh.
3. **Biến đổi logarit (`log_area`, `log_price`):** cả diện tích (skew = 6,10) và giá bán (skew = 11,13) đều lệch phải rất mạnh. Phép lấy logarit tự nhiên đưa `log_area` về độ lệch 1,18 và `log_price` về độ lệch **0,89**, giúp giảm ảnh hưởng của các bất động sản siêu lớn/siêu đắt và cải thiện rõ rệt quan hệ tuyến tính với các đặc trưng đầu vào.
4. **Mã hóa và chuẩn hóa đặc trưng:**
   - Bộ đặc trưng cơ sở (`FEATURE_COLS` trong `src/features.py`) gồm 11 cột: 5 biến số (`log_area`, `floor_count`, `frontage_width`, `bedroom_count`, `bathroom_count`), 5 cờ nhị phân (4 cờ `*_missing` từ bước tiền xử lý và `is_commercial`) và 1 biến phân loại (`district`).
   - Ở giai đoạn huấn luyện mô hình hồi quy và phân lớp (`src/train.py`), nhóm bổ sung thêm đặc trưng `ward_name` (phường/xã, mã hóa one-hot cùng `district` với `handle_unknown = "ignore"`) để phản ánh độ chi tiết vị trí tốt hơn (giúp giảm test MAE của Random Forest từ 3,73 xuống 3,415 tỷ VNĐ).
   - Các cột số được chuẩn hóa bằng `StandardScaler` (cho Linear Regression, KNN, K-means) hoặc `MinMaxScaler` (cho `MultinomialNB` nhằm đảm bảo giá trị không âm), còn các cờ nhị phân giữ nguyên.

#### 4.4.2. Chia train/test và rời rạc hóa biến mục tiêu

Dữ liệu được chia theo tỷ lệ 80/20 phân tầng theo 10 phân vị của `log_price` thành **81.473 dòng train** (`data/processed/train.csv`) và **20.369 dòng test** (`data/processed/test.csv`).

Để phục vụ bài toán phân lớp phân khúc giá theo nội dung bài giảng về rời rạc hóa [15], [16], biến giá liên tục `price_billion` được rời rạc hóa bằng phương pháp **chia khoảng độ sâu bằng nhau (equal-frequency / quantile binning)** theo hai mốc phân vị **33%** và **66% tính riêng trên tập train**, sau đó áp dụng cùng cặp ngưỡng này cho tập test. Hai ngưỡng thu được là **8,45 tỷ VNĐ** và **15,50 tỷ VNĐ** (Bảng 4.3).

*Bảng 4.3. Ngưỡng phân khúc giá và số lượng bản ghi trên tập train và test (nguồn: `reports/price_class_thresholds.csv`)*

| Phân khúc | Khoảng giá (tỷ VNĐ) | Số tin train | Tỷ lệ train (%) | Số tin test | Tỷ lệ test (%) |
| --- | --- | ---: | ---: | ---: | ---: |
| Thấp | ≤ 8,45 | 26.908 | 33,0 | 6.760 | 33,2 |
| Trung bình | 8,45 – 15,50 | 26.913 | 33,0 | 6.692 | 32,9 |
| Cao | > 15,50 | 27.652 | 33,9 | 6.917 | 34,0 |
| **Tổng** | **1,06 – 1.500,00** | **81.473** | **100,0** | **20.369** | **100,0** |

![Tỷ lệ 3 phân khúc giá trên tập train và test](../reports/figures/03_phan_khuc_gia.png)

*Hình 4.10. Tỷ lệ phân bố ba phân khúc giá trên tập train và tập test.*

Như thể hiện ở Hình 4.10, tỷ lệ ba lớp Thấp / Trung bình / Cao ở cả hai tập đều cân bằng xấp xỉ 33% / 33% / 34% (chênh lệch nhỏ ở lớp Cao do làm tròn giá và các căn có giá bằng đúng mốc ngưỡng). Sự cân bằng lớp này giúp các mô hình phân lớp không bị thiên vị lớp đa số và chỉ số Accuracy phản ánh trung thực năng lực phân loại. Đồng thời, mức giá khu vực `log_ppm_quan` (trung vị `ln(giá/m²)` của từng quận trên tập train) được lưu ra `reports/district_price_level.csv` để phục vụ phân cụm K-means và ứng dụng web.

### 4.5. Phân tích khám phá dữ liệu (EDA)

Bảng 4.4 tổng hợp các chỉ số thống kê mô tả của 7 thuộc tính số sau làm sạch trên toàn bộ 101.842 tin đăng.

*Bảng 4.4. Thống kê mô tả các thuộc tính số sau làm sạch (n = 101.842; nguồn: `reports/eda_describe.csv`)*

| Thuộc tính | Trung bình | Độ lệch chuẩn | Min | Q1 (25%) | Trung vị (50%) | Q3 (75%) | Max | Độ lệch (skew) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Diện tích (m²) | 59,96 | 45,84 | 10,0 | 38,0 | 48,0 | 65,0 | 1.000,0 | 6,10 |
| Số tầng | 5,13 | 1,26 | 1,0 | 5,0 | 5,0 | 5,0 | 15,0 | 0,63 |
| Mặt tiền (m) | 4,88 | 1,85 | 1,0 | 4,0 | 4,5 | 5,0 | 30,0 | 4,86 |
| Phòng ngủ | 3,95 | 1,27 | 1,0 | 3,0 | 4,0 | 4,0 | 15,0 | 3,70 |
| Phòng vệ sinh | 4,01 | 1,17 | 1,0 | 4,0 | 4,0 | 4,0 | 15,0 | 3,81 |
| Giá (tỷ VNĐ) | 17,48 | 24,61 | 1,0 | 7,5 | 11,6 | 18,8 | 1.500,0 | 11,13 |
| Giá/m² (triệu) | 264,47 | 123,33 | 20,0 | 187,5 | 236,0 | 311,4 | 2.000,0 | 2,06 |

Nhìn chung, một căn nhà riêng điển hình tại Hà Nội trong bộ dữ liệu có diện tích trung vị **48 m²** (khoảng tứ phân vị 38–65 m²), **5 tầng**, mặt tiền **4,5 m**, 4 phòng ngủ, 4 phòng vệ sinh, giá bán trung vị **11,6 tỷ VNĐ** và đơn giá **236 triệu VNĐ/m²**. Tuy nhiên, giá trị trung bình của giá bán (17,48 tỷ) cao hơn trung vị tới 50,7% và độ lệch chuẩn (24,61 tỷ) vượt cả trung bình, phản ánh đuôi phải kéo dài bởi nhóm nhà mặt phố lớn và khách sạn trung tâm.

#### 4.5.1. Phân phối các thuộc tính và biến mục tiêu

![Phân phối các thuộc tính số](../reports/figures/03_phan_bo_thuoc_tinh.png)

*Hình 4.11. Phân phối các thuộc tính số (phần màu xám biểu thị giá trị được điền trung vị theo quận ở bước tiền xử lý).*

Hình 4.11 cho thấy hai đặc điểm quan trọng cần lưu ý cho bước mô hình hóa:
- Diện tích và giá/m² có dạng gần chuông khi vẽ trên thang logarit, tập trung chủ yếu ở khoảng 30–80 m² và 150–350 triệu/m².
- Ở bốn cột có dữ liệu thiếu (số tầng thiếu 25,9%, mặt tiền 36,3%, phòng ngủ 41,2%, phòng vệ sinh 47,3%), phần màu xám tập trung dày đặc tại các mốc trung vị (5 tầng, 4 phòng ngủ, 4 phòng vệ sinh, mặt tiền 4,0–4,5 m). Hiện tượng dồn cột này giải thích lý do cần giữ lại các cờ `*_missing` trong mô hình hồi quy/phân lớp và cần thận trọng khi đưa hai cột số phòng vào thuật toán phân cụm K-means.

![Phân phối giá gốc và sau biến đổi log](../reports/figures/03_phan_bo_gia_log.png)

*Hình 4.12. Phân phối giá bán gốc (trái, cắt hiển thị ở 100 tỷ) và sau khi biến đổi logarit tự nhiên `ln(giá)` (phải).*

Hình 4.12 minh họa trực quan hiệu quả của phép biến đổi logarit: phân phối giá gốc bị nén chặt về phía trái với đuôi phải rất dài (độ lệch **11,13**), trong khi `ln(giá)` có dạng gần đối xứng với độ lệch giảm mạnh xuống còn **0,89**. Đây là cơ sở trực tiếp để huấn luyện các mô hình hồi quy trên `ln(giá)` thay vì giá gốc, giúp hàm mất mát bình phương không bị chi phối bởi một số ít căn nhà giá hàng trăm đến 1.500 tỷ.

#### 4.5.2. Phân bố giá/m² theo quận/huyện

![Giá/m² theo quận/huyện](../reports/figures/03_gia_m2_theo_quan.png)

*Hình 4.13. Phân bố giá/m² theo 24 nhóm quận/huyện (sắp xếp theo trung vị giảm dần; số trong ngoặc là số tin đăng).*

Hình 4.13 cho thấy sự phân tầng không gian rất rõ rệt của thị trường nhà đất Hà Nội:
- **Nhóm dẫn đầu (nội thành lõi):** Hoàn Kiếm vượt trội hoàn toàn với trung vị **555,56 triệu/m²** (giá trung vị 37,40 tỷ; 1.123 tin), gần gấp đôi quận đứng thứ hai là Cầu Giấy (**300,00 triệu/m²**; 13.168 tin). Kế tiếp là Đống Đa (278,79 triệu/m²; 12.306 tin), Tây Hồ (272,22 triệu/m²; 6.622 tin) và Ba Đình (269,09 triệu/m²; 7.130 tin).
- **Nhóm trung gian (quận ven nội thành và đô thị mới):** Thanh Xuân, Hai Bà Trưng, Hà Đông, Nam Từ Liêm, Hoàng Mai, Long Biên, Bắc Từ Liêm có trung vị xoay quanh 200–260 triệu/m².
- **Nhóm ngoại thành:** Thanh Trì, Hoài Đức, Đan Phượng, Gia Lâm, Đông Anh nằm ở khoảng 100–150 triệu/m²; thấp nhất là Thường Tín (77,69 triệu/m²), Quốc Oai (75,56 triệu/m²), Mê Linh (56,00 triệu/m²), nhóm `"Khác"` (55,56 triệu/m²) và Sóc Sơn (**44,44 triệu/m²**).

Khoảng chênh lệch tới hơn **12 lần** giữa Hoàn Kiếm và Sóc Sơn, cùng với độ trải rộng lớn bên trong từng quận (đặc biệt tại Hoàn Kiếm, Tây Hồ, Ba Đình — nơi nhà mặt phố và nhà trong ngõ chênh giá mạnh), khẳng định vị trí hành chính là đặc trưng không thể thiếu, đồng thời gợi ý việc bổ sung cấp phường/xã (`ward_name`) để giảm phương sai nội quận cho mô hình dự đoán.

#### 4.5.3. Quan hệ giữa các thuộc tính và giá bán

![Quan hệ diện tích và giá](../reports/figures/03_dien_tich_gia.png)

*Hình 4.14. Biểu đồ mật độ (hexbin) thể hiện quan hệ giữa diện tích và giá bán trên thang log–log kèm đường hồi quy tuyến tính.*

Trên Hình 4.14, đám mây điểm tập trung thành một dải tuyến tính dương rất rõ với phương trình ước lượng:

> ln(giá) = −2,36 + 1,24 · ln(diện tích)

Đáng chú ý, hệ số góc **1,24 > 1** cho thấy khi diện tích tăng 1%, tổng giá bán tăng trung bình khoảng 1,24% — tức đơn giá/m² có xu hướng tăng theo quy mô thửa đất. Trong thực tế thị trường Hà Nội, những căn nhà diện tích lớn (trên 80–100 m²) thường nằm ở mặt phố, khu phân lô ô tô tránh hoặc phục vụ kinh doanh nên có đơn giá/m² cao hơn nhà nhỏ trong ngõ hẹp. Tuy nhiên, tại cùng một mức diện tích, giá vẫn dao động theo chiều dọc khá rộng do khác biệt về quận/phường và vị trí mặt phố/ngõ.

![Giá theo số tầng và số phòng ngủ](../reports/figures/03_gia_theo_tang_phong.png)

*Hình 4.15. Phân bố giá bán theo số tầng (trái, 75.424 tin gốc) và theo số phòng ngủ (phải, 59.842 tin gốc).*

Để tránh sai lệch do giá trị điền trung vị, Hình 4.15 chỉ xét các tin có dữ liệu gốc. Kết quả cho thấy giá trung vị tăng đều theo số tầng (từ 1–2 tầng lên đến 8–10+ tầng) và theo số phòng ngủ. Riêng nhóm nhà 1 tầng (thường là nhà cấp 4 trên thửa đất rộng hoặc đất vị trí tốt chờ xây mới) có độ trải rộng hơn nhóm 2–3 tầng, còn nhóm từ 7–10+ tầng tăng vọt về giá do phần lớn là chung cư mini, tòa nhà văn phòng hoặc khách sạn.

![Ma trận tương quan Pearson và Spearman](../reports/figures/03_tuong_quan.png)

*Hình 4.16. Ma trận tương quan Pearson (trái) và tương quan hạng Spearman (phải) giữa các thuộc tính số và biến mục tiêu.*

Từ Hình 4.16, có thể rút ra một số nhận xét quan trọng cho bước chọn đặc trưng và xây dựng mô hình:
- Theo tương quan hạng Spearman với giá bán (`price_billion`), **diện tích** dẫn đầu với **ρ = 0,791** (Pearson gốc r = 0,811), tiếp theo là **mặt tiền** (ρ = 0,442; Pearson 0,489), **số tầng** (ρ = 0,334), **số phòng ngủ** (ρ = 0,317), **cờ nhà kinh doanh** (ρ = 0,276) và **phòng vệ sinh** (ρ = 0,236).
- Tương quan Pearson giữa số phòng ngủ/vệ sinh với giá gốc rất nhỏ (0,045 và 0,050) trong khi Spearman cao hơn nhiều (0,317 và 0,236), do ảnh hưởng của các ngoại lai giá bán và việc đặt NaN/điền trung vị cho tin trên 15 phòng ở bước tiền xử lý.
- Giữa các đặc trưng độc lập có hiện tượng đa cộng tuyến mức vừa: diện tích tương quan với mặt tiền (Spearman 0,459), phòng ngủ tương quan với phòng vệ sinh (Spearman 0,453). Điều này gợi ý các mô hình cây (Random Forest, XGBoost) sẽ xử lý tương tác phi tuyến và cộng tuyến tốt hơn Linear Regression.
- Cột `price_per_m2` có tương quan rất cao với `price_billion` (Spearman 0,773), tái khẳng định lý do loại bỏ cột này khỏi đầu vào mô hình để tránh rò rỉ nhãn.

#### 4.5.4. Biến động theo thời gian và khác biệt của nhóm nhà kinh doanh

![Trung vị giá/m² theo tuần đăng tin](../reports/figures/03_gia_m2_theo_thoi_gian.png)

*Hình 4.17. Diễn biến trung vị giá/m² theo tuần đăng tin trong giai đoạn tháng 06–08/2025 (xét các tuần có từ 200 tin trở lên).*

Hình 4.17 cho thấy trong 3 tháng thu thập dữ liệu (06–08/2025), trung vị giá/m² theo tuần dao động hẹp và ổn định trong khoảng **227,3 – 249,1 triệu VNĐ/m²**, không xuất hiện xu hướng tăng/giảm đột biến theo thời gian. Do đó, việc chia train/test ngẫu nhiên có phân tầng (thay vì chia theo mốc thời gian) và không đưa ngày đăng làm đặc trưng dự đoán là hợp lý trong phạm vi dữ liệu 3 tháng này.

![So sánh nhà kinh doanh và nhà để ở](../reports/figures/03_nha_kinh_doanh.png)

*Hình 4.18. So sánh phân bố giá bán (trái) và giá/m² (phải) giữa nhà để ở (90.367 tin) và nhà kinh doanh (11.475 tin).*

Hình 4.18 cho thấy sự tách biệt rõ rệt giữa hai nhóm: nhà kinh doanh có quy mô trung vị **75 m²** và **7 tầng** (so với **45 m²** và **5 tầng** ở nhà để ở), dẫn tới giá bán trung vị đạt **18,5 tỷ VNĐ** (gấp 1,76 lần mức **10,5 tỷ VNĐ** của nhà để ở) và đơn giá đạt **260,0 triệu/m²** (cao hơn mức **232,4 triệu/m²** của nhà để ở). Kết quả này khẳng định giá trị thực tiễn của đặc trưng `is_commercial` được bổ sung ở mục 4.4.

---

## CHƯƠNG 5. KHAI PHÁ DỮ LIỆU VÀ KẾT QUẢ *(phần TV2: mục 5.3 – 5.4)*

### 5.3. Phân cụm K-means phân khúc thị trường

#### 5.3.1. Lựa chọn đặc trưng và số cụm k

Mục tiêu của bước phân cụm K-means [11] là khám phá các nhóm nhà có cấu trúc tương đồng về đặc điểm vật lý, công năng và vị trí thị trường. Nhóm thiết kế tập đặc trưng phân cụm **không đưa giá bán của chính căn nhà (`price_billion` hoặc `price_per_m2`) vào đầu vào**, vì hai lý do:
1. Nếu đưa giá vào, biến giá (dao động 1–1.500 tỷ) sẽ chi phối khoảng cách Euclid, khiến các cụm chỉ đơn thuần là "rẻ – trung bình – đắt" — trùng lặp với bài toán phân lớp ở mục 5.2 và không mang lại góc nhìn mới về cấu trúc sản phẩm.
2. Khi tích hợp vào ứng dụng web demo (Chương 6), người dùng nhập thông số nhà để ước lượng giá nên chưa có giá thực tế; việc phân cụm chỉ dựa trên thông số căn nhà và mức giá chung của quận giúp xác định cụm độc lập với sai số dự đoán giá.

Để phản ánh yếu tố vị trí trong không gian số liên tục, mỗi quận được đại diện bằng **mức giá khu vực (`log_ppm_quan`)** — là trung vị `ln(giá/m²)` của các tin thuộc quận đó **tính riêng trên tập train** (dao động từ 44,1 triệu/m² ở Sóc Sơn đến 548,8 triệu/m² ở Hoàn Kiếm). Toàn bộ đặc trưng được chuẩn hóa bằng `StandardScaler` trên tập train trước khi huấn luyện K-means.

Nhằm kiểm tra ảnh hưởng của hai cột số phòng có tỷ lệ điền trung vị cao (41,2% và 47,3%), nhóm so sánh hai bộ đặc trưng trên dải số cụm k từ 2 đến 10:
- **Bộ A (5 đặc trưng):** `log_area`, `floor_count`, `frontage_width`, `is_commercial`, `log_ppm_quan`.
- **Bộ B (7 đặc trưng):** Bộ A bổ sung `bedroom_count` và `bathroom_count`.

![Chọn số cụm k bằng phương pháp elbow và silhouette](../reports/figures/06_chon_k.png)

*Hình 5.7. So sánh giá trị Inertia theo phương pháp Elbow (trái) và hệ số Silhouette trên mẫu 10.000 tin (phải) giữa Bộ A và Bộ B với k từ 2 đến 10.*

Từ Hình 5.7, nhóm rút ra hai quyết định:
- **Chọn Bộ A:** tại mọi giá trị k từ 2 đến 10, Bộ A đều cho hệ số Silhouette cao hơn Bộ B (chẳng hạn tại k = 4: **0,242** so với **0,207**; tại k = 5: **0,292** so với **0,200**). Điều này xác nhận rằng hai cột số phòng bị điền trung vị nhiều đã làm nhiễu và giảm độ tách biệt giữa các cụm.
- **Chọn k = 4:** tại k = 2 và k = 3, hệ số Silhouette đạt mức cao (0,516 và 0,509) chủ yếu do biến nhị phân `is_commercial` và nhóm diện tích siêu lớn tách thô dữ liệu thành 2–3 khối, chưa phân biệt được nhà ở nội thành và ngoại thành. Từ k = 4, đường Elbow gấp khúc rõ (Inertia giảm nhanh từ 298,1 nghìn → 248,8 nghìn → 209,7 nghìn rồi bắt đầu thoải dần về 180,3 nghìn tại k = 5) và tạo ra 4 phân khúc thị trường trực quan, có ý nghĩa thực tế rõ rệt.

#### 5.3.2. Hồ sơ các cụm và trực quan hóa kết quả

Sau khi huấn luyện K-means trên 81.473 bản ghi tập train (`n_init = 20`, `random_state = 42`), các cụm được đánh số lại từ 0 đến 3 theo thứ tự tăng dần của giá bán trung vị. Bảng 5.4 trình bày hồ sơ đặc trưng của 4 cụm.

*Bảng 5.4. Hồ sơ 4 cụm K-means trên tập train (giá trị trung vị; nguồn: `reports/cluster_profile.csv`)*

| Cụm | Tên phân khúc | Số tin | Tỷ lệ tin | Diện tích (m²) | Số tầng | Mặt tiền (m) | Tỷ lệ KD (%) | Giá/m² khu vực (tr) | Giá trung vị (tỷ) | Giá/m² trung vị (tr) | Quận phổ biến |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | Nhà nhỏ ngoài trung tâm | 32.891 | 40,4% | 40 | 5 | 4,1 | 0,1 | 206,5 | 7,4 | 193,3 | Long Biên (19%), Hoàng Mai (15%), Hà Đông (15%) |
| 1 | Nhà để ở nội thành | 36.795 | 45,2% | 52 | 5 | 4,6 | 0,0 | 271,9 | 15,0 | 276,0 | Cầu Giấy (23%), Đống Đa (20%), Thanh Xuân (15%) |
| 2 | Nhà cao tầng kinh doanh / CCMN | 8.596 | 10,6% | 70 | 7 | 4,6 | 99,9 | 259,6 | 17,9 | 256,8 | Đống Đa (17%), Cầu Giấy (16%), Nam Từ Liêm (14%) |
| 3 | Nhà diện tích lớn / mặt tiền rộng | 3.191 | 3,9% | 150 | 5 | 10,0 | 17,3 | 271,9 | 47,0 | 340,9 | Tây Hồ (19%), Cầu Giấy (18%), Đống Đa (13%) |

*Kiểm tra độ ổn định trên tập test:* khi áp dụng bộ phân cụm đã huấn luyện lên 20.369 tin của tập test, cơ cấu tỷ lệ tin mỗi cụm hầu như không đổi (lần lượt 40,7%; 44,8%; 10,6%; 4,0% — lệch tối đa 0,4 điểm %) và trung vị giá bán khớp rất sát (7,39; 15,00; 18,50 và 47,00 tỷ VNĐ). Điều này khẳng định cấu trúc 4 phân khúc ổn định và không bị quá khớp vào tập train.

![Tâm cụm theo đơn vị độ lệch chuẩn](../reports/figures/06_tam_cum.png)

*Hình 5.8. Tọa độ tâm của 4 cụm trên 5 đặc trưng chuẩn hóa (đơn vị độ lệch chuẩn so với trung bình toàn tập train).*

![Chiếu các cụm lên không gian PCA 2D](../reports/figures/06_pca_cum.png)

*Hình 5.9. Biểu đồ phân tán 4 cụm K-means chiếu lên 2 thành phần chính đầu tiên của PCA (mẫu 6.000 tin; tổng phương sai giải thích 60,6%).*

![Phân bố giá và giá/m² theo cụm](../reports/figures/06_gia_theo_cum.png)

*Hình 5.10. Phân bố giá bán (trái) và giá/m² (phải) theo 4 cụm K-means.*

Kết hợp Hình 5.8, Hình 5.9 và Hình 5.10, đặc trưng và ý nghĩa thị trường của từng cụm được diễn giải như sau:
- **Cụm 0 – Nhà nhỏ ngoài trung tâm (40,4%, trung vị 7,4 tỷ):** có giá trị âm ở cả 5 đặc trưng chuẩn hóa (Hình 5.8), nổi bật ở mức giá khu vực thấp (−0,71 độ lệch chuẩn) và diện tích nhỏ (−0,51). Đây là phân khúc nhà ở dân sinh phổ thông, phù hợp nhu cầu mua để ở tầm tài chính dưới 10 tỷ tại các quận ven nội thành (Long Biên, Hoàng Mai, Hà Đông) và các huyện ngoại thành.
- **Cụm 1 – Nhà để ở nội thành (45,2%, trung vị 15,0 tỷ):** cụm chiếm tỷ trọng lớn nhất thị trường, tập trung tại Cầu Giấy, Đống Đa, Thanh Xuân với mức giá khu vực cao (+0,55 độ lệch chuẩn), diện tích trung bình 52 m², 5 tầng và 100% là nhà để ở (`is_commercial = 0`). Dù diện tích chỉ lớn hơn Cụm 0 khoảng 30%, giá bán trung vị cao gấp đôi do chênh lệch giá đất nội thành (276,0 so với 193,3 triệu/m²).
- **Cụm 2 – Nhà cao tầng kinh doanh / CCMN (10,6%, trung vị 17,9 tỷ):** tách biệt hoàn toàn trên trục `is_commercial` (+2,80 độ lệch chuẩn) và nổi trội về số tầng (+1,03, trung vị 7 tầng) cùng diện tích (+0,76, trung vị 70 m²). Nhóm này phản ánh phân khúc đầu tư khai thác dòng tiền (chung cư mini, căn hộ dịch vụ, tòa nhà cho thuê) tập trung gần các khu đại học và trung tâm việc làm (Đống Đa, Cầu Giấy, Nam Từ Liêm).
- **Cụm 3 – Nhà diện tích lớn / mặt tiền rộng (3,9%, trung vị 47,0 tỷ):** phân khúc cao cấp nhất, tách rõ trên không gian PCA (Hình 5.9, nơi PC1 giải thích 38,7% và PC2 giải thích 21,9% phương sai) nhờ giá trị vượt trội ở mặt tiền (+3,69 độ lệch chuẩn, trung vị 10,0 m) và diện tích (+2,22, trung vị 150 m²). Nhóm này chủ yếu là nhà mặt phố lớn, biệt thự phố hoặc tòa nhà thương mại tại Tây Hồ, Cầu Giấy, Đống Đa với đơn giá cao nhất (trung vị 340,9 triệu/m²).

Dù giá bán không được dùng trong quá trình phân cụm, Hình 5.10 cho thấy bốn cụm vẫn tách tầng rất rõ về mức giá bán (trung vị tăng dần 7,4 → 15,0 → 17,9 → 47,0 tỷ), chứng minh các đặc trưng vật lý, công năng và khu vực đã phản ánh sát cấu trúc phân tầng của thị trường. Đường ống phân cụm (`StandardScaler` + `KMeans`) được lưu tại `models/kmeans.joblib` để ứng dụng Streamlit (Chương 6) gắn nhãn phân khúc thị trường cho mỗi căn nhà người dùng nhập vào.

### 5.4. Kết quả kiểm định giả thuyết

Bảng 5.5 tổng hợp kết quả kiểm định thống kê cho bốn giả thuyết H1–H4 đã đặt ra ở Chương 3 (ở mức ý nghĩa α = 0,05).

*Bảng 5.5. Tổng hợp kết quả kiểm định giả thuyết (α = 0,05; nguồn: `reports/hypothesis_tests.csv`)*

| Giả thuyết | Kiểm định sử dụng | Thống kê kiểm định | p-value | Độ lớn ảnh hưởng | Kết luận |
| --- | --- | --- | --- | --- | --- |
| **H1** | ANOVA một yếu tố (`ln` giá/m²) | F = 2.432,6 | < 0,001 | η² = 0,355 | Bác bỏ H0 → **Ủng hộ** |
| **H1** | Kruskal-Wallis (giá/m²) | H = 29.105,7 | < 0,001 | ε² = 0,286 | Bác bỏ H0 → **Ủng hộ** |
| **H2** | Pearson `ln(diện tích)` – `ln(giá)` | r = 0,819 | < 0,001 | r² = 0,671 | Bác bỏ H0 → **Ủng hộ** |
| **H2** | Spearman diện tích – giá | ρ = 0,791 | < 0,001 | – | Bác bỏ H0 → **Ủng hộ** |
| **H3** | Permutation importance (RF, test) | Top 3: Diện tích, Quận/huyện, Số tầng | – | R² test = 0,848* | **Ủng hộ một phần** |
| **H4** | Mann-Whitney U một phía (giá/m²) | U = 631.868.652 | < 0,001 | r_rb = 0,219 | Bác bỏ H0 → **Ủng hộ** |

*\*Lưu ý: Giá trị R² = 0,848 ở dòng H3 là của mô hình Random Forest huấn luyện riêng trong notebook EDA (`03_eda.ipynb`) trên bộ 11 đặc trưng (chưa gồm `ward_name`, học trên `log_price`) nhằm đo độ quan trọng hoán vị của từng thuộc tính; kết quả chính thức của mô hình hồi quy (có bổ sung `ward_name`) là R² = 0,866, MAE = 3,415 tỷ VNĐ ở Bảng 5.1.*

![Độ quan trọng hoán vị của các thuộc tính](../reports/figures/03_do_quan_trong.png)

*Hình 5.11. Độ quan trọng hoán vị (permutation importance) của 11 thuộc tính trên tập test theo mô hình Random Forest (mức giảm R² trung bình ± độ lệch chuẩn qua 5 lần lặp; nguồn: `reports/feature_importance_rf.csv`).*

**Diễn giải chi tiết từng giả thuyết:**

1. **Giả thuyết H1 (Được ủng hộ hoàn toàn):** cả kiểm định tham số ANOVA trên `ln(giá/m²)` (F = 2.432,6; p < 0,001) và kiểm định phi tham số Kruskal-Wallis trên giá/m² gốc (H = 29.105,7; p < 0,001) đều cho phép bác bỏ H0. Hệ số độ lớn ảnh hưởng rất cao (**η² = 0,355** và **ε² = 0,286**), nghĩa là riêng yếu tố quận/huyện đã giải thích khoảng **28,6% đến 35,5%** tổng biến thiên của đơn giá/m² nhà riêng tại Hà Nội. Kết quả này củng cố quan sát ở Hình 4.13 và giải thích vì sao việc bổ sung thêm thông tin vị trí chi tiết hơn (`ward_name`) ở mục 5.1 giúp mô hình hồi quy cải thiện rõ rệt.
2. **Giả thuyết H2 (Được ủng hộ hoàn toàn):** diện tích và giá bán có tương quan dương rất mạnh theo cả Pearson trên thang log–log (**r = 0,819**, p < 0,001; r² = 0,671 — riêng `ln(diện tích)` giải thích 67,1% phương sai của `ln(giá)`), Pearson trên thang gốc (r = 0,811) lẫn Spearman (**ρ = 0,791**, p < 0,001). Kết quả này tương đồng với các nghiên cứu trước đây về thị trường bất động sản Việt Nam [2], [3].
3. **Giả thuyết H3 (Được ủng hộ một phần):** kết quả permutation importance trên Hình 5.11 cho thấy ba thuộc tính quan trọng nhất lần lượt là **Diện tích** (giảm R² trung bình **1,086 ± 0,020**), **Quận/huyện** (**0,171 ± 0,002**) và **Số tầng** (**0,137 ± 0,003**), tiếp theo là Phòng vệ sinh (0,073), Cờ thiếu số tầng (0,029), Cờ thiếu phòng vệ sinh (0,021), trong khi **Mặt tiền** chỉ đứng thứ 7 (**0,021 ± 0,001**). Như vậy, giả thuyết H3 đúng với hai yếu tố hàng đầu (Diện tích và Quận/huyện), nhưng **Số tầng đóng góp mạnh hơn Mặt tiền** trong dữ liệu thực tế. Có hai nguyên nhân chính giải thích hiện tượng này:
   - *Chất lượng dữ liệu gốc:* cột mặt tiền bị thiếu tới **36,3%** sau khi trích xuất tiêu đề (phải điền trung vị theo quận), trong khi số tầng đã được khôi phục mạnh từ tiêu đề (tỷ lệ thiếu giảm từ 60,6% xuống còn **25,9%**), nên số tầng giữ lại nhiều tín hiệu thật hơn.
   - *Hiện tượng chia sẻ thông tin khi hoán vị:* mặt tiền có tương quan dương đáng kể với diện tích (Spearman 0,459); do đó khi xáo trộn riêng cột mặt tiền, một phần thông tin về quy mô căn nhà vẫn được giữ qua diện tích và số tầng, làm mức giảm R² riêng lẻ của mặt tiền nhỏ hơn kỳ vọng.
   - Đáng chú ý, các cờ thiếu như `floor_count_missing` (0,029) và `bathroom_count_missing` (0,021) cũng mang lại đóng góp dương rõ rệt, cho thấy hành vi người đăng tin bỏ trống thuộc tính có liên hệ nhất định với phân khúc nhà (ví dụ nhà cũ/đất có nhà cấp 4 thường không ghi số tầng hay số phòng), khẳng định lợi ích của việc tạo cờ `*_missing` ở bước tiền xử lý.
4. **Giả thuyết H4 (Được ủng hộ hoàn toàn):** kiểm định Mann-Whitney U một phía cho kết quả U = 631.868.652 (p < 0,001) với hệ số độ lớn ảnh hưởng mức vừa **r_rb = 0,219**, xác nhận nhà kinh doanh có đơn giá/m² cao hơn có ý nghĩa thống kê so với nhà để ở (trung vị 260,0 so với 232,4 triệu/m²). Điều này chứng minh việc trích xuất cờ `is_commercial` từ tiêu đề vừa có cơ sở thống kê vững chắc, vừa đóng vai trò hạt nhân giúp thuật toán K-means tách riêng phân khúc nhà cao tầng kinh doanh / chung cư mini (Cụm 2) ở mục 5.3.
