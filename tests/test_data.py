"""Kiểm tra dữ liệu: hanoi_clean.csv, train/test, ngưỡng phân khúc, mức giá khu vực."""
import numpy as np
import pandas as pd
import pytest

import features as ft

CLEAN_COLS = [
    "name", "district_name", "ward_name", "area", "floor_count", "frontage_width",
    "bedroom_count", "bathroom_count", "published_at", "floor_count_missing",
    "frontage_width_missing", "bedroom_count_missing", "bathroom_count_missing",
    "price_billion", "price_per_m2",
]
NUM_COLS = ["area", "floor_count", "frontage_width", "bedroom_count", "bathroom_count"]


# ---------------------------------------------------------------- hanoi_clean.csv
def test_clean_so_dong_va_cot(clean_df):
    assert len(clean_df) == 101_842
    assert list(clean_df.columns) == CLEAN_COLS


def test_clean_khong_con_gia_tri_thieu(clean_df):
    assert not clean_df.drop(columns=["name"]).isna().any().any()


def test_clean_gia_va_dien_tich_hop_le(clean_df):
    assert (clean_df["price_billion"] > 0).all()
    assert clean_df["area"].between(10, 1000).all()
    for col in NUM_COLS[1:]:
        assert (clean_df[col] >= 1).all(), col


def test_clean_co_missing_chi_la_0_1(clean_df):
    for col in [c for c in clean_df.columns if c.endswith("_missing")]:
        assert set(clean_df[col].unique()) <= {0, 1}, col


def test_clean_gia_m2_khop_gia_va_dien_tich(clean_df):
    # price_per_m2 (triệu/m²) = price_billion (tỷ) * 1000 / area, làm tròn 2 chữ số.
    # Dung sai 0,05 vì có dòng tính giá/m² trước khi làm tròn giá (vd 185,18 so với 185,20).
    expected = clean_df["price_billion"] * 1000 / clean_df["area"]
    assert np.allclose(clean_df["price_per_m2"], expected, atol=0.05)


def test_clean_chi_co_ha_noi_va_thoi_gian_06_08_2025(clean_df):
    dates = pd.to_datetime(clean_df["published_at"])
    assert dates.min() >= pd.Timestamp("2025-06-01")
    assert dates.max() < pd.Timestamp("2025-09-01")
    assert clean_df["district_name"].nunique() <= 30


# ---------------------------------------------------------------- train / test
def test_split_kich_thuoc_80_20(split, clean_df):
    train, test = split
    assert len(train) + len(test) == len(clean_df)
    assert len(test) / (len(train) + len(test)) == pytest.approx(ft.TEST_SIZE, abs=0.001)


def test_split_co_du_cot_mo_hinh_va_khong_co_tieu_de(split):
    for df in split:
        assert set(ft.FEATURE_COLS + [ft.TARGET_REG, ft.TARGET_LOG, ft.TARGET_CLS]) <= set(df.columns)
        assert "name" not in df.columns  # tiêu đề tin đã bỏ khỏi train/test


@pytest.mark.xfail(strict=True, reason=(
    "Lỗi dữ liệu đã biết: 4.012 tin trùng mọi thuộc tính, chỉ khác tiêu đề (cùng căn đăng lại) "
    "→ 6,3% tập test có bản sao trong train. Nhóm giữ nguyên dữ liệu và ghi nhận ở phần Hạn chế "
    "của báo cáo (bỏ các căn này với Random Forest chưa dùng phường/xã: MAE 3,73 → 3,86 tỷ)."))
def test_split_khong_trung_dong_giua_train_va_test(split):
    train, test = split
    key = ["district_name", "ward_name", "area", "floor_count", "frontage_width",
           "bedroom_count", "bathroom_count", "published_at", "price_billion"]
    overlap = train[key].merge(test[key].drop_duplicates(), on=key)
    # Có thể trùng ngẫu nhiên vài tin giống hệt nhau, nhưng không được trùng hàng loạt
    assert len(overlap) / len(test) < 0.01


def test_split_log_price_dung(split):
    for df in split:
        assert np.allclose(df[ft.TARGET_LOG], np.log(df[ft.TARGET_REG]))
        assert np.allclose(df["log_area"], np.log(df["area"]))


def test_split_phan_tang_theo_gia(split):
    train, test = split
    # Phân tầng theo 10 nhóm phân vị giá: trung vị hai tập gần như bằng nhau
    assert test[ft.TARGET_REG].median() == pytest.approx(train[ft.TARGET_REG].median(), rel=0.03)


# ---------------------------------------------------------------- ngưỡng phân khúc, mức giá khu vực
def test_nguong_phan_khuc_tinh_tren_train(split):
    train, _ = split
    t1, t2 = ft.load_thresholds()
    q1, q2 = train[ft.TARGET_REG].quantile(list(ft.CLASS_QUANTILES)).values
    assert (t1, t2) == pytest.approx((q1, q2))
    assert t1 < t2


def test_nhan_phan_khuc_khop_nguong(split):
    thresholds = ft.load_thresholds()
    for df in split:
        expected = ft.price_to_class(df[ft.TARGET_REG].to_numpy(), thresholds)
        assert (expected == df[ft.TARGET_CLS].to_numpy()).all()


def test_ba_phan_khuc_can_bang(split):
    train, _ = split
    share = train[ft.TARGET_CLS].value_counts(normalize=True)
    assert set(share.index) == set(ft.CLASS_LABELS)
    assert share.between(0.30, 0.37).all()


def test_muc_gia_khu_vuc_chi_tinh_tren_train(split):
    train, _ = split
    level = pd.read_csv(ft.LEVEL_PATH).set_index("district")["log_ppm_quan"]
    expected = ft.district_price_level(train)
    assert np.allclose(level.sort_index(), expected.sort_index())


def test_huyen_it_tin_da_gop_khac(split):
    train, test = split
    counts = pd.concat(split)["district_name"].value_counts()
    rare = counts[counts < ft.MIN_DISTRICT].index
    for df in (train, test):
        assert (df.loc[df["district_name"].isin(rare), "district"] == ft.OTHER).all()
        assert not df.loc[~df["district_name"].isin(rare), "district"].eq(ft.OTHER).any()
