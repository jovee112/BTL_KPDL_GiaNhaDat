# Tổng quan tài liệu – ghi chú của TV4

Nguồn cho mục 2.1 trong `docs/BaoCao_TV4_Chuong2-6_TLTK.docx`. Thông tin trích dẫn (tác giả, tên bài, nơi đăng, tập/số/trang, năm, DOI) đã đối chiếu metadata Crossref (`https://api.crossref.org/works/<DOI>`); nội dung lấy từ tóm tắt (OpenAlex, Semantic Scholar, trang chỉ mục), riêng bài [2] đọc toàn văn.

## Bài đã chọn

| # | Bài | Dữ liệu | Phương pháp | Kết quả | Mức xác minh |
| --- | --- | --- | --- | --- | --- |
| 1 | Tran, Le, Phuong, Nguyen (2025), *Risk Governance and Control* 15(1), doi:10.22495/rgcv15i1p3 | 78.704 giao dịch BĐS Hà Nội | LR và biến thể; RF, GB, KNN, bagged CART; MAE, RMSE, R², k-fold CV | Nhóm nâng cao tốt hơn, RF tốt nhất (tóm tắt không có số) | Tóm tắt |
| 2 | Ha, Nguyen, Pham, Nguyen (2025), *Int. Real Estate Rev.* 28(4): 505–527, doi:10.53383/100412 | 28.156 tin đăng alonhadat.com.vn + mật độ dân số, GRDP | LR, Ridge, Lasso, ElasticNet, SVR, RF, XGBoost, LightGBM, CatBoost, RANSAC, Huber, Theil–Sen, MLP; SHAP | Toàn quốc: CatBoost R² 0,510 (LR −0,171); Hà Nội: XGBoost R² 0,691 (train 8.748 / test 828); TP.HCM: RF R² 0,623 | Toàn văn (Bảng 2–4) |
| 3 | Tran H. T. M. et al. (2024), KSE 2024, pp. 1–6, doi:10.1109/KSE63888.2024.11063561 | Tin quảng cáo căn hộ TP.HCM | RF, CatBoost, GB, LightGBM; MAE, RMSE, R² | Diện tích, quận, phường, đường ảnh hưởng mạnh nhất | Tóm tắt |
| 4 | Park, Bae (2015), *Expert Syst. Appl.* 42(6): 2928–2934, doi:10.1016/j.eswa.2014.11.040 | 5.359 townhouse Fairfax County (MLS) | Phân lớp: C4.5, RIPPER, Naïve Bayes, AdaBoost | RIPPER chính xác nhất | Tóm tắt |
| 5 | Ho, Tang, Wong (2021), *J. Property Res.* 38(1): 48–70, doi:10.1080/09599916.2020.1832558 | ~40.000 giao dịch Hồng Kông, >18 năm | SVM, RF, GBM; MSE, RMSE, MAPE | RF, GBM tốt hơn SVM | Tóm tắt |

## Còn cần kiểm tra

- [1] Crossref chỉ có trang đầu (27), chưa có trang cuối nên trích dẫn đang bỏ số trang. Tác giả thứ ba Crossref ghi given = "Ta Thu", family = "Phuong" → đang viết "T. T. Phuong"; nếu tên đúng là Tạ Thu Phương thì sửa theo bản gốc trên trang tạp chí.
- [3] Crossref ghi tác giả thứ ba là Hoang Nam K. Nguyen, OpenAlex ghi Van Hoang Nguyen → nên mở IEEE Xplore để chốt.
- [5] Bài đăng trực tuyến 19/10/2020, in trong số năm 2021 (vol. 38).
- Bài giảng của thầy trong TLTK chưa có năm.

## Bài dự phòng (chỉ xác minh metadata)

- Q. Truong, M. Nguyen, H. Dang, B. Mei, "Housing price prediction via improved machine learning techniques," *Procedia Comput. Sci.*, vol. 174, pp. 433–442, 2020, doi:10.1016/j.procs.2020.06.111 – dữ liệu Bắc Kinh, có stacking; chưa đọc được số liệu.
- N. H. Van et al., "Predicting Hanoi house prices using machine learning," Springer LNNS, 2024, pp. 375–384, doi:10.1007/978-981-97-3299-9_31.
- B. M. A. Nguyen et al., "Application of machine learning for condominium price prediction using real-time web scraped data: Evidence from Hanoi's emerging market," Springer Proc. Bus. Econ., 2026, pp. 374–386, doi:10.1007/978-981-95-9113-8_31 – 22.565 tin căn hộ batdongsan.com (08–11/2025).
