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

## 28/11 – Kiểm tra các nhánh và tiến độ thành viên
- **Làm gì:** fetch và so sánh các nhánh `eda`, `model`, `app` với `dev`; đọc nhật ký từng người; gộp thử (`git merge-tree`) để tìm xung đột trước khi gộp thật.
- **Phát hiện:**
  - Bản `train.py` đầu tiên của TV3 chỉ chạy trên 5.000 dòng và tự chia train/test từ `hanoi_clean.csv`, nên ngưỡng phân khúc lệch với TV2 (8,5/15,79 so với 8,45/15,50 tỷ).
  - TV4 sửa `train.py`, notebook 04–05 và 2 file kết quả, tức là sửa phần của TV3 (commit `b6f2790`, `e8439c4`). Cùng lúc đó TV3 tự viết lại `train.py`, nên có 2 bộ số liệu khác nhau và gộp `model` với `app` bị xung đột 11 file.
- **Quyết định:**
  - `train.py` là phần của TV3, nên TV3 chốt bản cuối. TV3 chọn bản của TV4 (CV 5-fold trên toàn bộ train, thêm `ward_name`, lưu mô hình dạng dict có nén) và giữ hai hàm vẽ biểu đồ của mình (commit `de8c637`).
  - TV4 gộp `dev` vào `app`, lấy bản của `dev` cho 11 file xung đột và sửa `tests/test_train.py` theo `train.py` mới, không sửa `train.py`.
  - Nhắc cả nhóm: thấy lỗi ở phần người khác thì nhắn người đó, không tự sửa.

## 28/11 – Quyết định về tin trùng
- **Phát hiện (TV4 báo):** còn 4.012 tin trùng mọi thuộc tính, chỉ khác tiêu đề (cùng căn đăng lại). 6,3% tập test có bản sao trong train. Bỏ các tin này thì MAE của RF tăng từ 3,73 lên 3,86 tỷ.
- **Quyết định:** giữ nguyên dữ liệu và ghi vào phần Hạn chế của báo cáo. Lý do: sửa lúc này phải chạy lại cả chuỗi (train/test, ngưỡng phân khúc, K-means, 7 mô hình, app, báo cáo) trong khi chỉ còn 1 ngày, mà sai số chỉ thay đổi khoảng 0,13 tỷ. Test tương ứng trong `tests/test_data.py` giữ `xfail`.

## 28/11 – Gộp code của cả nhóm vào `dev`
- **Làm gì:** gộp lần lượt 3 nhánh vào `dev` (`--no-ff`) và push:
  1. `eda` (TV2), commit `79afc47`: không xung đột; `load_split()` đọc đúng 81.473 / 20.369 dòng.
  2. `model` (TV3), commit `f7eac07`: không xung đột; `train.py` biên dịch và import được.
  3. `app` (TV4), commit `247ed06`: không xung đột; `pytest` 57 đạt, 8 bỏ qua (thiếu `.joblib`), 1 xfail.
- **Kết quả:**
  - `dev` có đủ code của 4 người; `eda`, `model`, `app` không còn commit nào chưa gộp.
  - Số liệu chính thức (`reports/results.csv`): Random Forest test MAE 3,415 tỷ, RMSE 8,804, R² 0,866; ID3 test Accuracy 0,777, F1 0,776.
  - Cài `pytest` vào `.venv`.

## 28/11 – Mẫu báo cáo và cập nhật tiến độ
- **Làm gì:**
  - Viết `docs/mau_bao_cao_nhap.md`: dàn ý theo kế hoạch, tên người viết từng mục, bảng số liệu chính thức lấy từ `reports/*.csv`, tên file hình cho từng mục, các chỗ `[TODO]`.
  - Sửa mục Tiến độ trong `CLAUDE.md`: bỏ dòng giao TV1 bỏ tin trùng (TV4 thêm, trái với quyết định ở trên), thêm phân công bản nháp và lịch 29/11.
  - Nhắn cả nhóm pull `dev` và nộp bản nháp trước 11h ngày 29/11.
- **Kết quả:** commit `2024d90` (mẫu báo cáo), `fbe9496` (CLAUDE.md).

## 28/11 – Viết báo cáo Chương 1 và mục 4.1–4.3
- **Làm gì:**
  - Chương 1 (5 trang): lý do chọn đề tài, mục tiêu, 3 câu hỏi nghiên cứu (nối sang H1–H4 ở Chương 3), phát biểu 3 bài toán (Bảng 1.1), phạm vi, quy trình 7 bước (Bảng 1.2), cấu trúc báo cáo.
  - Mục 4.1–4.3 (10 trang, 9 hình, 2 bảng): nguồn dữ liệu, mô tả dữ liệu thô (Bảng 4.1), 8 bước làm sạch (Bảng 4.2), mỗi bước có lý do và phương án đã thử rồi bỏ.
- **Quyết định:**
  - Dùng file Word của TV4 làm khuôn (Times New Roman 13, Heading 1–3, lề, kiểu bảng) để ghép không phải chỉnh định dạng.
  - Trích dẫn theo số trong danh sách TLTK của TV4; khi ghép sẽ đánh lại theo thứ tự xuất hiện.
  - Đổi thứ tự Hình 4.6–4.9 trong mẫu báo cáo cho khớp thứ tự xuất hiện; TV2 vẫn bắt đầu từ Hình 4.10, Bảng 4.3.
  - Ghi rõ 2 hạn chế của dữ liệu ngay trong 4.3 (4.012 tin trùng chỉ khác tiêu đề; trung vị điền thiếu tính trước khi chia train/test) để dùng lại ở Kết luận.
- **Cần kiểm tra:** tên 7 bước trong Bảng 1.2 so với hướng dẫn "Thực hành BTL" của thầy; con số "hơn 3,5 triệu tin, 06/2025–03/2026" trên trang Hugging Face.
- **Kết quả:** `docs/BaoCao_TV1_Chuong1.docx`, `docs/BaoCao_TV1_Chuong4_4.1-4.3.docx`; mở bằng Word, xuất PDF kiểm tra bố cục. Commit `cf0fcd0`.

## 28/11 – Gộp báo cáo của TV2, TV3, TV4 vào `dev`
- **Làm gì:** kiểm tra các nhánh lúc 23:45; đọc báo cáo của TV3 (đối chiếu số liệu với `reports/results.csv`); gộp `model` (TV3, báo cáo mục 2.2 + 5.1–5.2) và `app` (TV4, bổ sung số trang bài [1] trong TLTK) vào `dev`.
- **Phát hiện / vấn đề:**
  - Báo cáo TV3 dùng đúng số liệu chính thức (RF MAE 3,415, R² 0,866; ID3 được chọn theo CV F1 0,770), không còn số của bản chạy cũ; có giải thích R² 0,848 (H3) khác 0,866.
  - Lúc push, TV2 đã push thẳng lên `dev` (commit `bc2a76c`, `51db03d`) báo cáo `BaoCao_TV2_Phuc.docx` + `.md`, không qua nhánh riêng và PR. Chỉ thêm file mới, không xung đột.
  - Báo cáo TV2 đủ Chương 3, 4.4–4.5, 5.3–5.4, số hình/bảng khớp mẫu, nhưng dùng font Merriweather/Playfair Display thay vì Times New Roman 13. Báo cáo TV3 có trang bìa và TLTK riêng.
- **Quyết định:** gộp `origin/dev` (phần TV2) với bản đã gộp `model`, `app` rồi push lại, không ghi đè commit nào. Khi ghép báo cáo: đổi style phần TV2 về chuẩn chung, xóa bìa và TLTK riêng trong phần TV3. Nhắc TV2 làm trên nhánh riêng.
- **Kết quả:** `dev` có báo cáo của cả 4 người; `model`, `app`, `eda` không còn commit chưa gộp. Commit `95ca58f`, `7c5d38d`, `4848275`.

## 29/11 – Viết phần Kết luận
- **Làm gì:** viết Kết luận (3 trang): kết quả theo 3 câu hỏi nghiên cứu CH1–CH3 của mục 1.2.3, 7 hạn chế, 5 hướng phát triển.
- **Quyết định:** chỉ dùng số đã có trong `reports/*.csv` và trong chương của các thành viên (12,1% và 79,4% lấy từ Chương 6 của TV4; H4, cụm, silhouette lấy từ phần TV2). Hạn chế ghi đủ cả những điểm bất lợi cho kết quả (tin trùng, rò rỉ trung vị, silhouette 0,242).
- **Kết quả:** `docs/BaoCao_TV1_KetLuan.docx`, commit `142b7a5`.

## 29/11 – Kiểm tra đồng bộ số liệu toàn dự án
- **Làm gì:** đối chiếu 3 lớp: Git (các nhánh), dữ liệu (`train/test` với `hanoi_clean.csv`, các CSV trong `reports/`, output notebook 04–05), báo cáo (6 file Word, README, CLAUDE.md, mẫu báo cáo, `app.py`).
- **Phát hiện:**
  - Không có lỗi đồng bộ: số dòng nối tiếp đúng, ma trận nhầm lẫn khớp accuracy trong `results.csv`, mô hình chọn theo CV đúng như báo cáo; không còn số của bản chạy cũ; Hình 4.1–4.18, 5.1–5.11, 6.1–6.5 và các bảng đánh số liền mạch; trích dẫn đều thuộc [1]–[18].
  - Ngưỡng phân khúc 8,45 / 15,50 là phân vị 0,33 / 0,66 trong code (`CLASS_QUANTILES`), không phải 1/3 / 2/3.
  - "MAE 3,73" xuất hiện ở hai ngữ cảnh (thêm phường; bỏ tin trùng), cùng là RF chưa dùng phường/xã nhưng dễ gây hiểu nhầm.
- **Quyết định:** sửa câu trong Kết luận thành "Random Forest chưa dùng phường/xã (MAE 3,73 tỷ)".
- **Kết quả:** commit `d641f64`.

## 29/11 – Ghép báo cáo hoàn chỉnh
- **Làm gì:** viết bìa, lời cảm ơn, bảng phân công, danh mục từ viết tắt; ghép 6 file Word thành `docs/BaoCao_KPDL_HoanChinh.docx` (68 trang, 34 hình, 18 bảng). Cắt từng file theo chương bằng script Python (lxml), ghép và tạo mục lục bằng Word.
- **Quyết định:**
  - Chuẩn hóa định dạng chung: bỏ font gắn trực tiếp (phần TV2 dùng Andika/Merriweather) về Times New Roman 13; thu nhỏ hình quá khổ; xóa ghi chú cho người ghép, bìa và TLTK riêng của TV3, dòng "(phần TV2…)" trong tiêu đề.
  - Đánh lại trích dẫn theo thứ tự xuất hiện (bộ dữ liệu [14] → [1], Tran [1] → [2], …) và sắp lại TLTK theo thứ tự mới.
  - Chú thích hình/bảng dùng style riêng để tạo danh mục hình, danh mục bảng tự động; mỗi chương sang trang mới; phần đầu đánh số i–x, nội dung đánh số từ 1, bìa không đánh số.
- **Phát hiện / sửa:** (1) đoạn văn bắt đầu "Hình 4.2 cho thấy…" bị nhận nhầm là chú thích → chỉ nhận "Hình x.y." có dấu chấm; (2) ngắt section bị chèn vào mục lục (mục lục cũng chứa dòng "CHƯƠNG 1…") → chèn ngắt section trước khi tạo mục lục. Kiểm tra lại: trích dẫn xuất hiện theo thứ tự [1]…[18], danh mục đủ 34 hình, 15 bảng. Phần TV2 ghi độ lệch sau log là 0,89 nhưng Hình 4.12 in 0,88 (báo TV2).
- **Còn thiếu:** số nhóm, mã sinh viên, lớp trên bìa; năm của bài giảng (TLTK [4]).
- **Kết quả:** commit `8416923`.

## 29/11 – Chạy lại toàn bộ code từ bản clone sạch
- **Làm gì:** clone `dev` từ GitHub vào thư mục tạm, chạy `preprocess.py` → `features.py` → `train.py` (CV 5-fold toàn bộ train) → notebook 06 → `pytest`, rồi so kết quả với bản đã commit. Tổng thời gian khoảng 26 phút (train khoảng 24 phút).
- **Kết quả:**
  - `hanoi_clean.csv`, `train.csv`, `test.csv`, ngưỡng phân khúc và `cluster_profile.csv` giống hệt bản commit.
  - Random Forest, ID3, KNN, Naive Bayes, Linear Regression, Decision Tree cho số liệu như cũ (RF test MAE 3,4147, R² 0,866; ID3 accuracy 0,7767). Chỉ XGBoost lệch nhẹ do chạy đa luồng: test R² 0,8096 (bản commit 0,811), RMSE 10,495 (10,454); không ảnh hưởng việc chọn mô hình.
  - `pytest`: 65 đạt, 1 xfail (khi có đủ file mô hình).
  - Tính lại số trong Chương 6 bằng mô hình vừa huấn luyện: sai số tương đối trung vị 12,1%, xếp phân khúc bằng giá RF đúng 79,4%, ID3 đúng 77,7%, khớp báo cáo.

## 29/11 – Sửa lỗi nhỏ trong báo cáo hoàn chỉnh
- **Làm gì:** quét toàn văn bản báo cáo: thứ tự trích dẫn, dấu thập phân, khoảng trắng, ký hiệu m²/R², tham chiếu mục/hình/bảng, số liệu.
- **Phát hiện và sửa (trên bản ghép, bằng Word):**
  - 10 nhóm trích dẫn không tăng dần sau khi đánh lại số (vd `[5], [4]`) → sắp lại `[4], [5]`.
  - Phần TV2 ghi độ lệch của ln(giá) là 0,89 ở 2 chỗ; tính lại trên dữ liệu sạch được 0,8846 → sửa thành 0,88 cho khớp Hình 4.12.
  - Bảng 2.1 và Bảng 6.1 không được nhắc trong văn bản → thêm câu dẫn trước mỗi bảng.
- **Không phải lỗi:** Hình 5.2, 5.3 được nhắc qua cụm "Hình 5.1–5.3"; độ lệch 1,18 của log_area đúng; không còn dấu thập phân kiểu Anh, khoảng trắng kép, TODO hay chữ "TVx".
- **Còn lại:** năm của bài giảng trong TLTK (không tìm được nguồn trên máy); số nhóm, mã sinh viên, lớp trên bìa.

## Việc tiếp theo
- [x] Ghép code của TV2–TV4 vào `dev`
- [x] Báo cáo: Chương 1, mục 4.1–4.3, Kết luận, bìa, lời cảm ơn
- [x] Sửa lỗi nhỏ trong báo cáo hoàn chỉnh
- [x] Thu bản nháp báo cáo của TV2, TV3, TV4 trên `dev`
- [x] Ghép báo cáo hoàn chỉnh, đánh lại trích dẫn, mục lục
- [x] Chạy lại toàn bộ code từ bản clone sạch
- [ ] Điền số nhóm, mã sinh viên, lớp trên bìa; nhắc TV4 bổ sung năm bài giảng; nhắc TV2 sửa 0,88/0,89
- [ ] Cả nhóm đọc chéo báo cáo hoàn chỉnh
- [ ] Gộp `dev` vào `main`, nén thư mục, nộp
- [ ] 29/11: ghép báo cáo, đọc chéo, chạy lại toàn bộ code từ bản clone sạch
- [ ] Gộp `dev` vào `main`
- [ ] 29/11 tối: nén thư mục, nộp
