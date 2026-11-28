# Kế hoạch làm việc – TV4 Nguyễn Lại Trung Cần

**Vai trò:** Web demo, tài liệu · **Nhánh:** `app` (tạo từ `dev`, commit `a488665`)
**Thời gian:** tối 27/11 → hết 29/11/2026

## Phạm vi công việc

| Loại | Phụ trách |
| --- | --- |
| Code | `app/app.py` (Streamlit demo), `README.md`, `requirements.txt` |
| Báo cáo | Chương 2 – phần các nghiên cứu đã có (3–5 bài báo); Chương 6 – Triển khai ứng dụng; Tài liệu tham khảo (IEEE) |
| Quy trình | Nhật ký `docs/nhat_ky/TV4_Can.md`; PR `app` → `dev` để TV1 duyệt |

**Phụ thuộc:**
- `src/features.py` (TV2) mới có trên nhánh `eda`, chưa vào `dev`.
- `models/*.joblib` không có trên Git → phải tự chạy `features.py`, `train.py`, notebook 06 trên máy mình.
- `models/kmeans.joblib` (notebook 06) là dict `{"pipeline", "features", "remap", "names"}`.
- `train.py` (TV3) hiện dùng `district_name` + `ward_name`, giá gốc; `features.py` (TV2) dùng `district` + `is_commercial` + `log_price` → cần TV3 chốt đặc trưng trước khi gắn mô hình.

---

## Tối 27/11 (~30 phút) – Chuẩn bị

| # | Việc | Xong khi |
|---|---|---|
| 0.1 | Tạo `.venv` (Python 3.12) và cài thư viện: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` | `streamlit hello` chạy được |
| 0.2 | Nhắn TV3 chốt "hợp đồng mô hình" (tin nhắn bên dưới) | TV3 trả lời |
| 0.3 | Đẩy nhánh: `git push -u origin app` | Thấy nhánh `app` trên GitHub |

**Tin nhắn gửi TV3 (và TV2):**
> Khi lưu mô hình, bạn lưu giúp mình dạng dict giống `kmeans.joblib` của Phúc: `{"pipeline": ..., "features": [...], "target": "log_price" hoặc "price_billion"}` vào `models/best_regressor.joblib` và `best_classifier.joblib`. App sẽ đọc `features` để biết cần cột nào, đọc `target` để biết có phải `exp()` kết quả không. Bạn có dùng `ward_name` không? Nếu có thì app phải cho chọn phường.

---

## 28/11 sáng (8h–12h) – Khung app với mô hình giả, tìm bài báo

### Bước 1. Khung `app/app.py` (~2,5 giờ)

**Bố cục:**
```
Thanh bên (nhập liệu)                 Khu chính (kết quả)
- Quận/huyện  [selectbox]             ┌ Giá dự đoán: 12,4 tỷ  (~258 tr/m²)
- Diện tích (m²) [number]             ├ Phân khúc: Trung bình  (ngưỡng 8,45 / 15,5 tỷ)
- Số tầng, Mặt tiền (m)               ├ Cụm: Nhà để ở nội thành + mô tả cụm
- Phòng ngủ, Phòng VS                 ├ So sánh: giá/m² của căn này với trung vị quận
  [ô tích "Không rõ" cho từng trường] └ Bảng hồ sơ 4 cụm (cluster_profile.csv)
- [x] Nhà kinh doanh (CCMN/CHDV…)
- [Dự đoán]
```

**Cách viết để app không phụ thuộc vào cách TV3 chốt đặc trưng:**
1. Hàm `build_input(...)` tạo DataFrame 1 dòng chứa đủ mọi cột mà cả hai cách có thể dùng: `area`, `log_area`, `district_name`, `district`, `ward_name`, 4 cột số, 4 cờ `*_missing`, `is_commercial`. Pipeline của scikit-learn chọn cột theo tên, nên cột thừa không gây lỗi.
2. Khi người dùng tích "Không rõ": điền trung vị theo quận và đặt cờ `*_missing = 1`, đúng cách TV1 xử lý dữ liệu. Trung vị lấy từ `hanoi_clean.csv` một lần và cache lại.
3. Hàm `load_models()` dùng `@st.cache_resource`. Nếu thiếu file `.joblib` thì chuyển sang mô hình giả: giá = diện tích × giá/m² trung vị của quận. App luôn chạy được và hiện dòng cảnh báo "đang dùng mô hình tạm".
4. Phân khúc: ưu tiên `best_classifier`. Nếu chưa có thì tính theo ngưỡng trong `reports/price_class_thresholds.csv` (8,45 / 15,5 tỷ).
5. Cụm: `bundle["pipeline"].predict(df[bundle["features"]])`, rồi `remap` và `names` (theo ví dụ ở cuối notebook 06).

**Xong khi:** `streamlit run app/app.py` chạy, nhập thử 3 căn ra đủ giá, phân khúc và cụm (tạm thời là giả).
**Commit:** `TV4: khung giao diện Streamlit với mô hình tạm`

**Lưu ý:** `features.py` chưa có trên `dev`. Trong giai đoạn này, app đọc thẳng các file CSV trong `reports/`. Có thể lấy tạm từ nhánh `eda` để chạy thử, nhưng **không commit**:
```bash
git show origin/eda:reports/district_price_level.csv > reports/district_price_level.csv
git show origin/eda:reports/price_class_thresholds.csv > reports/price_class_thresholds.csv
git show origin/eda:reports/cluster_profile.csv > reports/cluster_profile.csv
```

### Bước 2. Tìm bài báo (~1,5 giờ)
- Tìm 5–6 bài trên Google Scholar, rồi chọn 3–5 bài. Từ khóa gợi ý: `house price prediction machine learning`, `real estate price Random Forest XGBoost`, `dự đoán giá nhà Hà Nội`, `Vietnam housing price prediction`.
- Mỗi bài ghi vào `docs/tong_quan_tai_lieu.md`: tác giả, năm, nơi đăng, dữ liệu, phương pháp, kết quả, điểm giống và khác bài của nhóm. Lưu luôn trích dẫn IEEE ngay lúc đọc.
- **Commit:** `TV4: tóm tắt tài liệu tham khảo`

---

## 28/11 chiều (13h–18h) – Gắn mô hình thật

| # | Việc | Điều kiện |
|---|---|---|
| 3.1 | Kiểm tra TV1 đã gộp `eda` và `model` vào `dev` chưa, rồi `git merge dev` vào `app` | Đã có PR được gộp |
| 3.2 | Tự tạo file mô hình: `python src/features.py`, `python src/train.py`, chạy notebook 06 | Có 3 file trong `models/` |
| 3.3 | Bỏ mô hình giả, gắn mô hình thật theo `features`/`target` trong bundle; có thể import `add_cluster_features`, `price_to_class` từ `features.py` | Kết quả khớp tương đối với giá thật của vài dòng trong `test.csv` |
| 3.4 | Thử trường hợp biên: diện tích 15 m² và 500 m², huyện thuộc "Khác", để trống mọi trường | Không lỗi, không ra giá âm |
| 3.5 | Chụp 3–4 ảnh giao diện vào `reports/figures/07_app_*.png` | Dùng cho Chương 6 |
| 3.6 | Cập nhật README: dùng `.venv` thay vì `venv`; thứ tự chạy `features.py` → `train.py` → notebook 06 → app | Người khác làm theo README chạy được |

**Commit:** `TV4: gắn mô hình thật vào app`, `TV4: cập nhật README hướng dẫn chạy`
Sau đó mở **PR `app` → `dev`**.

**Nếu đến 15h `model` vẫn chưa vào `dev`:** giữ mô hình giả, viết báo cáo trước, gắn mô hình vào buổi tối.

---

## 28/11 tối (19h–23h) – Viết báo cáo

- **Chương 2, phần các nghiên cứu đã có** (~1,5–2 trang): viết từ `docs/tong_quan_tai_lieu.md`, kết thúc bằng một bảng so sánh các bài.
- **Chương 6, Triển khai ứng dụng** (~2–3 trang):
  - 6.1 Kiến trúc: sơ đồ nhập liệu → tạo đặc trưng → 3 mô hình (hồi quy, phân lớp, K-means) → hiển thị
  - 6.2 Công nghệ: Streamlit, joblib, scikit-learn
  - 6.3 Giao diện: các ảnh chụp
  - 6.4 Ví dụ dự đoán: bảng 3 căn, so với giá thật
  - 6.5 Hạn chế: chưa có vị trí chi tiết, dữ liệu chỉ từ tháng 06–08/2025
- Ghi nhật ký `docs/nhat_ky/TV4_Can.md` cho mọi việc trong ngày.

---

## 29/11

| Giờ | Việc |
|---|---|
| Sáng | Gom TLTK IEEE của cả nhóm (bộ dữ liệu tinixai, scikit-learn, XGBoost, Streamlit, bài giảng của thầy, các bài báo). Cùng TV1 ghép báo cáo, đánh số hình và bảng. |
| Chiều | Chạy lại app từ đầu trên máy của người khác; đối chiếu số liệu Chương 6 với `results.csv` bản cuối; sửa lỗi |
| Tối | Đưa TV1 bản cuối để nộp |

---

## Danh sách kiểm tra khi xong

- [ ] `app/app.py` chạy được cả khi có và không có file `.joblib`
- [ ] Ra đủ giá, phân khúc và cụm; nhãn tiếng Việt có đơn vị
- [ ] README đúng các bước, `requirements.txt` đủ thư viện
- [ ] PR `app` → `dev` đã được TV1 gộp
- [ ] Chương 2 (phần của TV4), Chương 6, TLTK IEEE
- [ ] Nhật ký TV4 đã ghi đầy đủ
