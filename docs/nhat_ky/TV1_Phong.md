# Nhật ký công việc – TV1 Hà Tuấn Phong (trưởng nhóm)

**Vai trò:** dữ liệu, tiền xử lý, ghép code
**Phụ trách:** `src/load_data.py`, `src/preprocess.py`, notebook 01–02
**Công cụ hỗ trợ:** Claude Code

<!--
Mẫu một mục (mới nhất ở cuối file):

## dd/mm – Tên việc
- **Làm gì:**
- **Phát hiện / vấn đề:**
- **Quyết định:** (và lý do, phương án đã thử rồi bỏ nếu có)
- **Kết quả:** file, số liệu, commit
-->

## 26/11 – Lên kế hoạch và khung dự án
- **Làm gì:** chốt đề tài, bộ dữ liệu, phân công 4 người và dàn ý báo cáo trong file kế hoạch; tạo khung thư mục và Git local.
- **Quyết định:** dùng bộ [tinixai/vietnam-real-estates](https://huggingface.co/datasets/tinixai/vietnam-real-estates) (CC BY-NC 4.0), vì nó mới (2025–2026) và đủ lớn. Phạm vi là nhà riêng tại Hà Nội.
- **Kết quả:** commit `cc62a6b`, `6e0eb8c`.

## 27/11 – Tải và lọc dữ liệu
- **Làm gì:** tải 2 file `shard_0000`, `shard_0001` (700.150 tin toàn quốc, 19 cột). Lọc tỉnh Hà Nội, rồi lọc loại BĐS.
- **Phát hiện:**
  - Hà Nội có 245.009 tin, thuộc 5 loại: Nhà 52,2%, Căn hộ chung cư 24,9%, Đất 15,0%, Biệt thự/Nhà liền kề 7,1%, Shophouse 0,8%.
  - Cột `price` là chuỗi, đơn vị VNĐ.
- **Quyết định:** chỉ giữ loại "Nhà" để dữ liệu đồng nhất. Căn hộ định giá theo dự án và tầng; đất không có số tầng, số phòng.
- **Kết quả:**
  - 127.917 tin, đăng từ 01/06 đến 30/08/2025.
  - `data/raw/hanoi_house_raw.csv`, mẫu 5.000 dòng trong `data/sample/`.
  - Code: `src/load_data.py`.

## 27/11 – Làm sạch dữ liệu (lần đầu)
- **Làm gì:** viết `src/preprocess.py` gồm 8 bước:
  1. Bỏ tin thiếu giá.
  2. Bỏ tin lặp.
  3. Sửa giá sai đơn vị.
  4. Bỏ giá trị vô lý.
  5. Bỏ ngoại lai IQR theo quận.
  6. Trích số tầng, mặt tiền từ tiêu đề.
  7. Xử lý thiếu.
  8. Chuẩn hóa.
- **Phát hiện:**
  - Khoảng 15,6% tin là bản đăng lại.
  - 5 cột thiếu trên 60%.
  - Số tầng thiếu 60,6%, nhưng tiêu đề thường ghi "5 tầng", "7T".
- **Quyết định:**
  - Lấy log trước khi tính IQR, vì giá/m² lệch phải mạnh.
  - Tính IQR trong từng quận, vì mặt bằng giá các quận chênh nhau rất xa.
  - Điền thiếu bằng trung vị theo quận và thêm cờ `*_missing`.
- **Kết quả:** 101.943 tin sạch, nhật ký `reports/preprocess_log.csv`, commit `f2ea913`.

## 27/11 – Repo GitHub và nhánh `dev`
- **Làm gì:**
  - Push `main` lên GitHub.
  - Tạo nhánh `dev` để cả nhóm làm việc: mỗi người tạo nhánh riêng, rồi gộp vào `dev` qua pull request.
  - Thêm CLAUDE.md và điền tên thành viên vào README.
- **Kết quả:** commit `90187d7`, `3701a29`, `5151796`.

## 27/11 – Kiểm tra lại tiền xử lý
- **Làm gì:** kiểm tra `hanoi_clean.csv`: ô trống, khoảng giá trị, dòng trùng, tin cho thuê lẫn vào.
- **Phát hiện:**
  - Còn 6 dòng trùng hoàn toàn. Nguyên nhân: giá gốc lệch nhau 1 đồng (4.099.999.999 và 4.100.000.000), nên bước bỏ trùng không bắt được.
  - Đoạn code chuẩn hóa `house_direction` không bao giờ chạy, vì cột này đã bị bỏ ở bước 7.
- **Quyết định:** khi bỏ trùng, làm tròn giá tới triệu đồng. Cách này bắt thêm 21 tin trùng.
- **Kết quả:** 101.921 tin sạch, commit `8223474`.

## 27/11 – Notebook 01–02 và sửa bước ×1000
- **Làm gì:**
  - Notebook 01: mô tả dữ liệu thô.
  - Notebook 02: minh họa từng bước làm sạch, có phép đối chiếu số dòng với nhật ký.
  - Xuất 9 biểu đồ và 2 bảng cho báo cáo.
- **Phát hiện:** quy tắc cũ của bước 3 nhân 1.000 cho mọi tin giá dưới 1 tỷ nếu giá/m² sau khi sửa hợp lý. Đối chiếu 154 tin được sửa với giá ghi trong tiêu đề:
  - 57 tin khớp.
  - 18 tin cho thuê, ví dụ 11 triệu/tháng bị đổi thành 11 tỷ.
  - 7 tin điền giá/m² vào ô giá.
  - 6 tin lệch hẳn.
  - 66 tin không kiểm chứng được.
- **Quyết định:**
  - Chỉ nhân 1.000 khi giá trong tiêu đề xác nhận (lệch dưới 15%).
  - Đã thử bỏ hẳn các tin giá dưới 1 tỷ còn lại, nhưng cách đó mất cả nhà rẻ có thật (ví dụ nhà cấp 4 rộng 30 m², giá 750 triệu). Vì vậy giữ nguyên giá và để bước 4a, bước 5 tự lọc.
- **Kết quả:**
  - 57 tin được sửa. 169 tin còn lại bị bước 4a và bước 5 loại hết.
  - **101.842 tin sạch.**
  - Commit `51bf90b` (sửa tiền xử lý), `d461812` (notebook), `651e1cc` (tiến độ).
- **Ghi chú cho báo cáo:**
  - Giá vẫn lệch phải mạnh: trung vị 11,6 tỷ, lớn nhất 1.500 tỷ (khách sạn ở Hoàn Kiếm).
  - 92% số tin nằm ở 11 quận nội thành; Phú Xuyên chỉ còn 2 tin.
  - Trung vị dùng để điền thiếu được tính trước khi chia train/test (rò rỉ nhẹ).

## Việc tiếp theo
- [ ] Gộp `dev` vào `main` khi ổn định
- [ ] Ghép code của TV2–TV4, chạy lại toàn bộ từ đầu
- [ ] Báo cáo: chương 1, mục thu thập + tiền xử lý (chương 4), kết luận
