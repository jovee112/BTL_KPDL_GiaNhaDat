"""Kiểm tra web demo app/app.py: các hàm xử lý và giao diện (streamlit.testing)."""
import os
import shutil

import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier, DummyRegressor

import features as ft
from conftest import ROOT, requires_models

APP_PATH = os.path.join(ROOT, "app", "app.py")
KNOWN = {"floor_count": 5, "frontage_width": 4.0, "bedroom_count": 4, "bathroom_count": 4}
UNKNOWN = {k: None for k in KNOWN}
NO_MODELS = {"regressor": None, "classifier": None, "kmeans": None}


# ---------------------------------------------------------------- tạo dòng đầu vào
def test_build_input_giu_gia_tri_nguoi_dung_nhap(app_module):
    ref = app_module.load_reference()
    X = app_module.build_input(ref, "Cầu Giấy", None, 45.0, KNOWN, False)
    assert len(X) == 1
    for col, val in KNOWN.items():
        assert X.loc[0, col] == val
        assert X.loc[0, f"{col}_missing"] == 0
    assert X.loc[0, "ward_name"] == app_module.UNKNOWN_WARD
    assert X.loc[0, "log_area"] == pytest.approx(np.log(45))
    assert set(ft.FEATURE_COLS + ft.CLUSTER_FEATURES) <= set(X.columns)


def test_build_input_khong_ro_dien_trung_vi_quan(app_module):
    ref = app_module.load_reference()
    X = app_module.build_input(ref, "Hoàng Mai", None, 60.0, UNKNOWN, True)
    for col in UNKNOWN:
        assert X.loc[0, col] == ref["medians"].loc["Hoàng Mai", col]
        assert X.loc[0, f"{col}_missing"] == 1
    assert X.loc[0, "is_commercial"] == 1


def test_build_input_trung_vi_lay_tu_train(app_module, split):
    train, _ = split
    ref = app_module.load_reference()
    expected = train.groupby("district_name")["floor_count"].median()
    assert np.allclose(ref["medians"]["floor_count"].sort_index(), expected.sort_index())


def test_build_input_huyen_it_tin_thanh_khac(app_module):
    ref = app_module.load_reference()
    counts = pd.concat(ft.load_split())["district_name"].value_counts()
    rare = counts[counts < ft.MIN_DISTRICT].index[0]
    X = app_module.build_input(ref, rare, None, 80.0, KNOWN, False)
    assert X.loc[0, "district"] == ft.OTHER


# ---------------------------------------------------------------- phương án tạm khi chưa có mô hình
def test_du_doan_tam_khi_thieu_mo_hinh(app_module):
    ref = app_module.load_reference()
    X = app_module.build_input(ref, "Đống Đa", None, 50.0, KNOWN, False)
    price, source = app_module.predict_price(NO_MODELS, ref, X)
    assert price == pytest.approx(50 * ref["ppm"]["Đống Đa"] / 1000)
    assert source.startswith("Tạm")
    assert app_module.predict_class(NO_MODELS, X) == (None, None, None)
    assert app_module.predict_cluster(NO_MODELS, X) == (None, None)


# ---------------------------------------------------------------- đọc nhiều định dạng file mô hình
def _bundle(model, target=ft.TARGET_REG, **extra):
    return app_module_unpack({"pipeline": model, "features": ["log_area"], "target": target, **extra})


def app_module_unpack(obj):
    import app as module
    return module._unpack(obj)


def test_unpack_pipeline_tran_va_dict(app_module):
    X = pd.DataFrame({"log_area": [3.0, 4.0]})
    plain = DummyRegressor(strategy="constant", constant=7.0).fit(X, [7, 7])
    m = app_module._unpack(plain)
    assert m["features"] == ["log_area"] and m["target"] == ft.TARGET_REG
    m = app_module._unpack({"pipeline": plain, "features": ["log_area"], "model_name": "Thử"})
    assert app_module._model_name(m) == "Thử"


def test_target_log_price_duoc_doi_ve_ty(app_module):
    ref = app_module.load_reference()
    X = app_module.build_input(ref, "Cầu Giấy", None, 45.0, KNOWN, False)
    reg = DummyRegressor(strategy="constant", constant=np.log(12.0)).fit(X[["log_area"]], [0])
    models = dict(NO_MODELS, regressor=_bundle(reg, target=ft.TARGET_LOG, model_name="Giả"))
    price, source = app_module.predict_price(models, ref, X)
    assert price == pytest.approx(12.0)
    assert source == "Giả"


def test_xac_suat_phan_khuc_dung_thu_tu(app_module):
    ref = app_module.load_reference()
    X = app_module.build_input(ref, "Cầu Giấy", None, 45.0, KNOWN, False)
    y = ["Cao", "Thấp", "Trung bình", "Cao"]
    clf = DummyClassifier(strategy="prior").fit(pd.concat([X[["log_area"]]] * 4), y)
    label, proba, _ = app_module.predict_class(dict(NO_MODELS, classifier=_bundle(clf)), X)
    assert label == "Cao"
    assert list(proba.index) == ft.CLASS_LABELS          # Thấp → Trung bình → Cao
    assert proba.sum() == pytest.approx(1.0)


# ---------------------------------------------------------------- với mô hình thật
@requires_models
def test_moi_quan_deu_du_doan_duoc(app_module):
    ref = app_module.load_reference()
    models, errors = app_module.load_models()
    assert not errors
    for district in ref["districts"]:
        for area, values in [(45.0, KNOWN), (120.0, UNKNOWN)]:
            X = app_module.build_input(ref, district, None, area, values, False)
            price, _ = app_module.predict_price(models, ref, X)
            label, proba, _ = app_module.predict_class(models, X)
            cluster, name = app_module.predict_cluster(models, X)
            assert np.isfinite(price) and price > 0, district
            assert label in ft.CLASS_LABELS
            assert proba.sum() == pytest.approx(1.0)
            assert cluster in ft.CLUSTER_NAMES and name == ft.CLUSTER_NAMES[cluster]


@requires_models
def test_nha_lon_dat_hon_nha_nho_cung_quan(app_module):
    ref = app_module.load_reference()
    models, _ = app_module.load_models()
    prices = []
    for area in (30.0, 60.0, 120.0):
        X = app_module.build_input(ref, "Thanh Xuân", None, area, KNOWN, False)
        prices.append(app_module.predict_price(models, ref, X)[0])
    assert prices[0] < prices[1] < prices[2]


@requires_models
def test_sai_so_tren_mau_test(app_module, split):
    """Sai số tương đối trung vị trên 1.000 căn của tập test không vượt 25%."""
    _, test = split
    models, _ = app_module.load_models()
    sample = test.sample(1000, random_state=0)
    m = models["regressor"]
    pred = m["pipeline"].predict(sample[m["features"]])
    ape = np.abs(pred - sample[ft.TARGET_REG]) / sample[ft.TARGET_REG]
    assert np.median(ape) < 0.25


# ---------------------------------------------------------------- giao diện (streamlit.testing)
def _run(path, setup=None):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(path, default_timeout=180)
    at.run()
    if setup:
        setup(at)
        at.run()
    assert not at.exception, at.exception
    return at


def _metrics(at):
    return {m.label: m.value for m in at.metric}


@pytest.mark.slow
@requires_models
def test_giao_dien_mac_dinh():
    at = _run(APP_PATH)
    m = _metrics(at)
    assert not at.warning
    assert m["Giá dự đoán"].endswith("tỷ VNĐ")
    assert m["Theo mô hình phân lớp"] in ft.CLASS_LABELS
    assert m["Theo giá dự đoán"] in ft.CLASS_LABELS
    assert m["Thuộc cụm"][0].isdigit()
    assert [t.label for t in at.tabs] == ["Kết quả dự đoán", "Các cụm nhà", "Thông tin mô hình"]


@pytest.mark.slow
@requires_models
@pytest.mark.parametrize("district,area,unknown,commercial", [
    ("Hoàn Kiếm", 15.0, False, True),     # diện tích nhỏ hơn khoảng phổ biến
    ("Mê Linh", 500.0, True, False),      # diện tích lớn, mọi trường "Không rõ"
    ("Ba Vì", 80.0, True, False),         # huyện ít tin
])
def test_giao_dien_truong_hop_bien(district, area, unknown, commercial):
    def setup(at):
        at.sidebar.selectbox[0].set_value(district)
        at.sidebar.number_input[0].set_value(area)
        boxes = at.sidebar.checkbox
        if unknown:
            for cb in boxes[:4]:
                cb.check()
        if commercial:
            boxes[4].check()
    if district not in app_districts():
        pytest.skip(f"{district} không có trong dữ liệu")
    at = _run(APP_PATH, setup)
    price = float(_metrics(at)["Giá dự đoán"].split()[0].replace(".", "").replace(",", "."))
    assert price > 0
    if not 22 <= area <= 250:
        assert any("ngoài khoảng phổ biến" in i.value for i in at.info)


def app_districts():
    return set(ft.load_split()[0]["district_name"])


@pytest.mark.slow
def test_giao_dien_khi_chua_co_mo_hinh(tmp_path):
    """Chép app sang thư mục tạm có models/ rỗng: app phải chạy bằng phương án tạm."""
    import streamlit as st
    (tmp_path / "app").mkdir()
    (tmp_path / "models").mkdir()
    shutil.copy(APP_PATH, tmp_path / "app" / "app.py")
    for sub in ("src", "data", "reports"):
        os.symlink(os.path.join(ROOT, sub), tmp_path / sub)
    st.cache_resource.clear()
    st.cache_data.clear()
    at = _run(str(tmp_path / "app" / "app.py"))
    st.cache_resource.clear()
    assert at.warning and "chưa sẵn sàng" in at.warning[0].value
    m = _metrics(at)
    assert "Theo mô hình phân lớp" not in m and "Thuộc cụm" not in m
    ppm = pd.read_csv(ft.TRAIN_PATH).groupby("district_name")["price_per_m2"].median()["Cầu Giấy"]
    expected = 45 * ppm / 1000
    shown = float(m["Giá dự đoán"].split()[0].replace(".", "").replace(",", "."))
    assert shown == pytest.approx(expected, abs=0.01)
