"""Kiểm tra src/train.py: huấn luyện thử trên mẫu nhỏ, định dạng kết quả, file mô hình."""
import os

import joblib
import numpy as np
import pandas as pd
import pytest

import features as ft
import train
from conftest import ROOT, requires_models


@pytest.fixture(scope="module")
def mini_run(tmp_path_factory, split):
    """Chạy run_experiments trên 3.000 dòng train / 800 dòng test, ghi ra thư mục tạm."""
    out = tmp_path_factory.mktemp("train_out")
    tr, te = split
    small = (tr.sample(3000, random_state=1).reset_index(drop=True),
             te.sample(800, random_state=1).reset_index(drop=True))
    mp = pytest.MonkeyPatch()
    mp.setattr(train, "load_split", lambda: small)
    mp.setattr(train, "RESULTS_PATH", str(out / "results.csv"))
    mp.setattr(train, "CONFUSION_PATH", str(out / "confusion.csv"))
    mp.setattr(train, "FIGURE_DIR", str(out / "figures"))
    mp.setattr(train, "MODEL_DIR", str(out / "models"))
    results = train.run_experiments(task="all", cv_sample_size=None)
    mp.undo()
    return out, results, small


@pytest.mark.slow
def test_du_7_mo_hinh(mini_run):
    _, results, _ = mini_run
    reg = results[results["task"] == "regression"]["model"].tolist()
    cls = results[results["task"] == "classification"]["model"].tolist()
    assert reg == ["Linear Regression", "Decision Tree", "Random Forest", "XGBoost"]
    assert cls == ["ID3", "Naive Bayes", "KNN"]


@pytest.mark.slow
def test_chi_so_trong_khoang_hop_ly(mini_run):
    _, results, _ = mini_run
    reg = results[results["task"] == "regression"]
    cls = results[results["task"] == "classification"]
    assert (reg["test_mae"] > 0).all() and (reg["test_rmse"] >= reg["test_mae"]).all()
    assert (reg["test_r2"] <= 1).all()
    assert reg["test_r2"].max() > 0.5          # ít nhất một mô hình học được
    for col in ["test_accuracy", "test_f1_weighted", "cv_accuracy", "cv_f1_weighted"]:
        assert cls[col].between(0, 1).all(), col
    assert cls["test_accuracy"].max() > 1 / 3   # tốt hơn đoán ngẫu nhiên 3 lớp
    assert (results["cv_rows"] == 3000).all()   # CV mặc định trên toàn bộ train


@pytest.mark.slow
def test_ghi_du_file_ket_qua(mini_run):
    out, _, _ = mini_run
    saved = pd.read_csv(out / "results.csv")
    assert len(saved) == 7
    conf = pd.read_csv(out / "confusion.csv")
    assert len(conf) == 3 * 9 and conf.groupby("model")["count"].sum().eq(800).all()
    figs = sorted(os.listdir(out / "figures"))
    for name in ["04_mae.png", "04_rmse.png", "04_r2.png", "04_gia_thuc_te_du_doan.png",
                 "05_so_sanh_mo_hinh.png", "05_ma_tran_nham_lan.png"]:
        assert name in figs


@pytest.mark.slow
def test_mo_hinh_luu_dang_dict_va_chon_theo_cv(mini_run):
    out, results, (_, test) = mini_run
    reg = joblib.load(out / "models" / "best_regressor.joblib")
    cls = joblib.load(out / "models" / "best_classifier.joblib")
    for bundle in (reg, cls):
        assert set(bundle) >= {"pipeline", "features", "target", "model_name"}
        assert bundle["features"] == ft.FEATURE_COLS
    r = results[results["task"] == "regression"]
    c = results[results["task"] == "classification"]
    assert reg["model_name"] == r.loc[r["cv_mae"].idxmin(), "model"]
    assert cls["model_name"] == c.loc[c["cv_f1_weighted"].idxmax(), "model"]
    # Hồi quy học trên ln(giá) nhưng predict() trả về tỷ VNĐ
    pred = reg["pipeline"].predict(test[ft.FEATURE_COLS])
    assert (pred > 0).all()
    assert np.median(pred) == pytest.approx(test[ft.TARGET_REG].median(), rel=0.3)
    assert set(cls["pipeline"].predict(test[ft.FEATURE_COLS])) <= set(ft.CLASS_LABELS)


def test_cv_sample_none_dung_toan_bo():
    X = pd.DataFrame({"a": range(100)})
    y = pd.Series(range(100))
    Xs, ys = train._cv_sample(X, y, None)
    assert len(Xs) == 100
    Xs, ys = train._cv_sample(X, y, 40)
    assert len(Xs) == 40


def test_tham_so_sai_bao_loi():
    with pytest.raises(ValueError):
        train.run_experiments(task="sai")
    with pytest.raises(ValueError):
        train.run_experiments(task="all", cv_sample_size=3)


def test_kiem_tra_split_bat_nhan_sai(split):
    tr, te = split
    bad = te.copy()
    bad.loc[bad.index[0], ft.TARGET_CLS] = "Cao" if bad.iloc[0][ft.TARGET_CLS] != "Cao" else "Thấp"
    with pytest.raises(ValueError):
        train._validate_split(tr, bad)


# ---------------------------------------------------------------- kết quả đã commit
def test_results_csv_trong_repo_day_du():
    res = pd.read_csv(os.path.join(ROOT, "reports", "results.csv"))
    assert len(res) == 7
    assert (res["data_rows"] == 101_842).all()
    assert (res["train_rows"] == 81_473).all() and (res["test_rows"] == 20_369).all()
    cls = res[res["task"] == "classification"]
    t1, t2 = ft.load_thresholds()
    assert np.allclose(cls["low_price_threshold_billion"], t1)
    assert np.allclose(cls["high_price_threshold_billion"], t2)


@requires_models
def test_mo_hinh_trong_models_khop_results_csv():
    res = pd.read_csv(os.path.join(ROOT, "reports", "results.csv"))
    reg = joblib.load(os.path.join(ROOT, "models", "best_regressor.joblib"))
    cls = joblib.load(os.path.join(ROOT, "models", "best_classifier.joblib"))
    r = res[res["task"] == "regression"]
    c = res[res["task"] == "classification"]
    assert reg["model_name"] == r.loc[r["cv_mae"].idxmin(), "model"]
    assert cls["model_name"] == c.loc[c["cv_f1_weighted"].idxmax(), "model"]
