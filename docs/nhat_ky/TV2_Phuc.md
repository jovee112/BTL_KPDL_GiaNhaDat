# Nhật ký công việc – TV2 Dương Hồng Phúc

**Vai trò:** EDA, biến đổi, phân cụm
**Phụ trách:** `src/features.py`, notebook 03, 06 (K-means)

<!--
Ghi ngắn 3–5 dòng sau mỗi việc nhỏ. Mục mới nhất ở cuối file.

## dd/mm – Tên việc
- **Làm gì:**
- **Phát hiện / vấn đề:**
- **Quyết định:** (và lý do, phương án đã thử rồi bỏ nếu có)
- **Kết quả:** file, số liệu, commit
-->

## 27/11 – Tạo nhánh `eda` và môi trường `.venv`
- **Làm gì:** tạo nhánh `eda` từ `dev`, tạo môi trường `.venv` (Python 3.14) và cài các thư viện trong `requirements.txt` cùng `nbformat`, `nbconvert`, `ipykernel`.
- **Kết quả:** nhánh `eda` sẵn sàng, `.venv` đã nằm trong `.gitignore`.

## 27/11 – Biến đổi dữ liệu và chia train/test (`src/features.py`)
- **Làm gì:** viết `src/features.py` tạo đặc trưng, rời rạc hóa giá, chia train/test 80/20 và cung cấp các hàm dùng chung (`load_split`, `build_preprocessor`, `price_to_class`, `add_cluster_features`) cho TV3 và TV4.
- **Phát hiện / vấn đề:**
  - 7 huyện ngoại thành có dưới 30 tin (tổng 77 tin, ít nhất Phú Xuyên 2 tin).
  - Trong dữ liệu có lẫn bất động sản kinh doanh (CCMN, CHDV, khách sạn, tòa nhà văn phòng, nhà dòng tiền) có giá cao hơn hẳn nhà ở thông thường.
- **Quyết định:**
  - Gộp 7 huyện dưới 30 tin thành `"Khác"` để tránh cột one-hot gần rỗng và giữ ổn định thống kê.
  - Thêm cờ `is_commercial` trích từ tiêu đề (loại trừ các cụm "gần/cạnh/tựa/sát/view khách sạn", "15p ra phố") thay vì xóa dòng để giữ nguyên 101.842 tin sạch của TV1.
  - Chia train/test 80/20 (`random_state=42`) phân tầng theo 10 nhóm phân vị của `log_price`; tính ngưỡng phân vị 33%/66% trên tập train rồi áp cho test để tránh rò rỉ nhãn.
- **Kết quả:** `train.csv` (81.473 dòng), `test.csv` (20.369 dòng); ngưỡng phân khúc Thấp $\le$ 8,45 tỷ < Trung bình $\le$ 15,50 tỷ < Cao; `is_commercial = 1` chiếm 11.475 tin (11,3%); `reports/price_class_thresholds.csv`, `reports/district_price_level.csv`.

## 27/11 – EDA và kiểm định giả thuyết (`notebooks/03_eda.ipynb`)
- **Làm gì:** thống kê mô tả, vẽ 10 biểu đồ `reports/figures/03_*.png`, và kiểm định các giả thuyết H1–H3 cùng giả thuyết bổ sung H4 ($\alpha = 0{,}05$).
- **Phát hiện / vấn đề:**
  - Giá lệch phải rất mạnh (skew = 11,13), biến đổi `log_price` giúp phân phối gần đối xứng hơn.
  - Phần dư theo quận không chuẩn ($p = 7{,}50 \times 10^{-11}$) và phương sai không đồng nhất (Levene $W = 206{,}0, p < 0{,}001$), nên dùng thêm kiểm định phi tham số Kruskal-Wallis bên cạnh ANOVA.
  - Trên tập test, Random Forest đạt $R^2 = 0{,}848$ (dự đoán `log_price`). Top 3 thuộc tính quan trọng nhất là **Diện tích**, **Quận/huyện**, **Số tầng**; mặt tiền đứng thứ 7 (một phần do thiếu 36,3% đã điền trung vị theo quận).
- **Kết quả:**
  - H1 (giá/m² khác nhau giữa các quận): bác bỏ $H_0$ ($F = 2.432{,}6, \eta^2 = 0{,}355$; Kruskal-Wallis $H = 29.105{,}7, \varepsilon^2 = 0{,}286, p < 0{,}001$).
  - H2 (diện tích tương quan dương với giá): bác bỏ $H_0$ (Pearson ln–ln $r = 0{,}819, r^2 = 0{,}671$; Spearman $\rho = 0{,}791, p < 0{,}001$).
  - H3 (diện tích, quận, mặt tiền quan trọng nhất): ủng hộ một phần (Diện tích, Quận/huyện đúng; Số tầng vượt Mặt tiền).
  - H4 (nhà kinh doanh có giá/m² cao hơn nhà để ở): bác bỏ $H_0$ (Mann-Whitney $U = 631.868.652, p < 0{,}001, r_{rb} = 0{,}219$; trung vị 260,0 so với 232,4 tr/m²).
  - Bảng lưu tại `reports/eda_describe.csv`, `reports/feature_importance_rf.csv`, `reports/hypothesis_tests.csv`.

## 27/11 – Phân cụm K-means (`notebooks/06_phan_cum.ipynb`)
- **Làm gì:** phân cụm K-means trên tập train, so sánh 2 bộ đặc trưng (Bộ A không có số phòng; Bộ B thêm số phòng ngủ, vệ sinh), quét $k \in [2, 10]$ bằng elbow và silhouette, đặt tên cụm và lưu `models/kmeans.joblib`.
- **Phát hiện / vấn đề:**
  - Bộ A đạt silhouette cao hơn Bộ B ở mọi $k$ (tại $k=4$: 0,242 so với 0,207), chứng tỏ hai cột số phòng (41–47% giá trị điền trung vị) gây nhiễu cấu trúc cụm.
- **Quyết định:**
  - Không đưa giá của chính căn nhà vào đặc trưng phân cụm (để tránh trùng với phân lớp giá và giúp app dự đoán được cụm khi người dùng chưa biết giá); dùng mức giá khu vực `log_ppm_quan` tính trên train.
  - Chọn Bộ A và $k = 4$ (tại điểm gấp khúc elbow, tách 4 phân khúc rõ nghĩa).
- **Kết quả:** 4 cụm ổn định giữa train và test:
  - Cụm 0 – Nhà nhỏ ngoài trung tâm (40,4%, trung vị 7,40 tỷ, 40 m²).
  - Cụm 1 – Nhà để ở nội thành (45,2%, trung vị 15,00 tỷ, 52 m²).
  - Cụm 2 – Nhà cao tầng kinh doanh / CCMN (10,6%, trung vị 17,90 tỷ, 70 m², 7 tầng, 99,9% `is_commercial = 1`).
  - Cụm 3 – Nhà diện tích lớn / mặt tiền rộng (3,9%, trung vị 47,00 tỷ, 150 m², MT 10 m).
  - Lưu `models/kmeans.joblib`, `reports/cluster_profile.csv`, 4 biểu đồ `reports/figures/06_*.png`.
