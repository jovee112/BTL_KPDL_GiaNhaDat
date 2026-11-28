"""Kiểm tra các hàm trong src/features.py."""
import numpy as np
import pandas as pd
import pytest

import features as ft


# ---------------------------------------------------------------- cờ nhà kinh doanh
@pytest.mark.parametrize("title", [
    "Bán CCMN 7 tầng Cầu Giấy, dòng tiền 80tr/tháng",
    "Chung cư mini 20 phòng khép kín",
    "Bán tòa nhà văn phòng mặt phố",
    "Căn hộ dịch vụ cho thuê kín phòng",
    "Bán khách sạn 9 tầng phố cổ",
    "Nhà 12 phòng cho thuê, full nội thất",
    "Homestay Tây Hồ view hồ",
])
def test_is_commercial_nhan_dien_nha_kinh_doanh(title):
    assert ft.is_commercial(title) == 1


@pytest.mark.parametrize("title", [
    "Nhà 5 tầng 4 phòng ngủ ngõ ô tô",
    "Nhà đẹp gần khách sạn Daewoo, 4 tầng",
    "Cạnh khách sạn Mường Thanh, nhà 45m2",
    "Nhà phân lô, 15p ra phố cổ",
    "Bán nhà riêng Hoàng Mai, sổ đỏ chính chủ",
    "",
    None,
])
def test_is_commercial_khong_bat_nham_nha_o(title):
    assert ft.is_commercial(title) == 0


# ---------------------------------------------------------------- rời rạc hóa giá
def test_price_to_class_ranh_gioi():
    t = (8.45, 15.5)
    assert ft.price_to_class(8.45, t) == "Thấp"         # bằng ngưỡng dưới → Thấp
    assert ft.price_to_class(8.46, t) == "Trung bình"
    assert ft.price_to_class(15.5, t) == "Trung bình"   # bằng ngưỡng trên → Trung bình
    assert ft.price_to_class(15.51, t) == "Cao"
    assert ft.price_to_class(0.5, t) == "Thấp"
    assert ft.price_to_class(1500, t) == "Cao"


def test_price_to_class_mang_tra_ve_mang():
    out = ft.price_to_class(np.array([1.0, 10.0, 20.0]), (8.45, 15.5))
    assert list(out) == ["Thấp", "Trung bình", "Cao"]


def test_price_to_class_doc_nguong_tu_file():
    t1, t2 = ft.load_thresholds()
    assert ft.price_to_class(t1 - 0.01) == "Thấp"
    assert ft.price_to_class(t2 + 0.01) == "Cao"


# ---------------------------------------------------------------- tạo đặc trưng
def _row(**kw):
    base = {"district_name": "Cầu Giấy", "area": 50.0, "name": "Nhà đẹp", "price_billion": 10.0}
    base.update(kw)
    return pd.DataFrame([base])


def test_add_features_tao_cot_dung():
    df = ft.add_features(_row(), keep_districts=["Cầu Giấy"])
    assert df.loc[0, "district"] == "Cầu Giấy"
    assert df.loc[0, "log_area"] == pytest.approx(np.log(50))
    assert df.loc[0, "log_price"] == pytest.approx(np.log(10))
    assert df.loc[0, "is_commercial"] == 0


def test_add_features_gop_quan_ngoai_danh_sach():
    df = ft.add_features(_row(district_name="Phú Xuyên"), keep_districts=["Cầu Giấy"])
    assert df.loc[0, "district"] == ft.OTHER


def test_add_features_giu_is_commercial_co_san():
    df = ft.add_features(_row(is_commercial=1, name="Nhà để ở"), keep_districts=["Cầu Giấy"])
    assert df.loc[0, "is_commercial"] == 1


def test_add_features_khong_sua_du_lieu_goc():
    src = _row()
    ft.add_features(src, keep_districts=["Cầu Giấy"])
    assert "log_area" not in src.columns


def test_add_cluster_features_tra_muc_gia_quan():
    level = pd.read_csv(ft.LEVEL_PATH).set_index("district")["log_ppm_quan"]
    df = ft.add_cluster_features(_row())
    assert df.loc[0, "log_ppm_quan"] == pytest.approx(level["Cầu Giấy"])
    # Quận không có trong bảng → dùng mức của nhóm "Khác"
    df = ft.add_cluster_features(_row(district_name="Huyện Không Tồn Tại"))
    assert df.loc[0, "district"] == ft.OTHER
    assert df.loc[0, "log_ppm_quan"] == pytest.approx(level[ft.OTHER])


# ---------------------------------------------------------------- chống rò rỉ nhãn
def test_dac_trung_khong_chua_nhan_hay_van_ban():
    leak = {"price_billion", "price_per_m2", "log_price", "price_class", "name"}
    assert not leak & set(ft.FEATURE_COLS)
    assert not leak & set(ft.CLUSTER_FEATURES)


def test_build_preprocessor_chay_tren_train(split):
    train, _ = split
    sample = train.sample(500, random_state=0)
    for scale in (True, False):
        Xt = ft.build_preprocessor(scale=scale).fit_transform(sample[ft.FEATURE_COLS])
        assert Xt.shape[0] == 500
        assert not np.isnan(Xt).any()
