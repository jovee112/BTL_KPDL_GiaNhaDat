"""Web demo dự đoán giá nhà Hà Nội (Streamlit).

Cách chạy (từ thư mục gốc dự án):
    streamlit run app/app.py

Nhập thông tin một căn nhà → app trả về:
  1. Giá dự đoán (tỷ VNĐ) từ mô hình hồi quy     models/best_regressor.joblib  (src/train.py)
  2. Phân khúc giá Thấp / Trung bình / Cao        models/best_classifier.joblib (src/train.py)
  3. Cụm K-means                                  models/kmeans.joblib          (notebooks/06_phan_cum.ipynb)

Nếu chưa có file .joblib, app vẫn chạy với phương án tạm:
  - Giá   = diện tích × trung vị giá/m² của quận (tính trên train)
  - Phân khúc = theo ngưỡng trong reports/price_class_thresholds.csv
  - Cụm   = không hiển thị

File mô hình hồi quy/phân lớp có thể là Pipeline của scikit-learn, hoặc dict
{"pipeline": ..., "features": [...], "target": "price_billion" | "log_price"}.
Nếu target là log_price thì app lấy exp() để đổi về tỷ VNĐ.
"""
import os
import sys

import joblib
import numpy as np
import pandas as pd
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import features as ft  # noqa: E402

MODEL_DIR = os.path.join(ROOT, "models")
REGRESSOR_PATH = os.path.join(MODEL_DIR, "best_regressor.joblib")
CLASSIFIER_PATH = os.path.join(MODEL_DIR, "best_classifier.joblib")
KMEANS_PATH = os.path.join(MODEL_DIR, "kmeans.joblib")
CLUSTER_PROFILE_PATH = os.path.join(ROOT, "reports", "cluster_profile.csv")
RESULTS_PATH = os.path.join(ROOT, "reports", "results.csv")

UNKNOWN_WARD = "Không rõ"
OPTIONAL_FIELDS = {          # cột: (nhãn, đơn vị, bước nhập, giá trị nhỏ nhất, lớn nhất)
    "floor_count": ("Số tầng", "tầng", 1, 1, 15),
    "frontage_width": ("Mặt tiền", "m", 0.5, 1.0, 30.0),
    "bedroom_count": ("Phòng ngủ", "phòng", 1, 1, 15),
    "bathroom_count": ("Phòng vệ sinh", "phòng", 1, 1, 15),
}
AREA_RANGE = (10.0, 1000.0)  # khoảng diện tích có trong dữ liệu train
AREA_COMMON = (22.0, 250.0)  # phân vị 1%–99%: ngoài khoảng này dự đoán kém tin cậy


def vn(x, d=1) -> str:
    """Định dạng số kiểu Việt Nam: 1.234,5"""
    return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


# ---------------------------------------------------------------- Đọc dữ liệu tham chiếu
@st.cache_data
def load_reference():
    """Đọc train.csv một lần: danh sách quận/phường, trung vị theo quận, mức giá/m² theo quận."""
    train = pd.read_csv(ft.TRAIN_PATH)
    districts = sorted(train["district_name"].unique())
    wards = {
        d: sorted(w for w in g["ward_name"].dropna().unique() if w != UNKNOWN_WARD)
        for d, g in train.groupby("district_name")
    }
    medians = train.groupby("district_name")[list(OPTIONAL_FIELDS)].median()
    ppm = train.groupby("district_name")["price_per_m2"].median()        # triệu VNĐ/m²
    keep = sorted(set(train["district"]) - {ft.OTHER})                   # quận không bị gộp "Khác"
    thresholds = ft.load_thresholds()
    profile = pd.read_csv(CLUSTER_PROFILE_PATH) if os.path.exists(CLUSTER_PROFILE_PATH) else None
    results = pd.read_csv(RESULTS_PATH) if os.path.exists(RESULTS_PATH) else None
    return {
        "districts": districts, "wards": wards, "medians": medians, "ppm": ppm, "keep": keep,
        "thresholds": thresholds, "profile": profile, "results": results, "n_train": len(train),
    }


# ---------------------------------------------------------------- Đọc mô hình
def _unpack(obj, default_target=ft.TARGET_REG):
    """Chuẩn hóa file mô hình về dict {pipeline, features, target}."""
    if isinstance(obj, dict):
        model = obj["pipeline"]
        feats = obj.get("features") or list(getattr(model, "feature_names_in_", []))
        return {"pipeline": model, "features": feats, "target": obj.get("target", default_target),
                "extra": obj}
    return {"pipeline": obj, "features": list(getattr(obj, "feature_names_in_", [])),
            "target": default_target, "extra": {}}


@st.cache_resource
def load_models():
    """Trả về (models, errors). Thiếu file hoặc lỗi nạp → mô hình đó là None."""
    models, errors = {}, {}
    for key, path in [("regressor", REGRESSOR_PATH), ("classifier", CLASSIFIER_PATH),
                      ("kmeans", KMEANS_PATH)]:
        models[key] = None
        if not os.path.exists(path):
            errors[key] = f"chưa có `{os.path.relpath(path, ROOT)}`"
            continue
        try:
            models[key] = _unpack(joblib.load(path))
        except Exception as e:  # sai phiên bản thư viện, file hỏng...
            errors[key] = f"không nạp được `{os.path.relpath(path, ROOT)}`: {e}"
    return models, errors


def _model_name(m) -> str:
    """Tên mô hình: lấy từ bundle (model_name), nếu không có thì lấy tên lớp của bước cuối."""
    if m["extra"].get("model_name"):
        return m["extra"]["model_name"]
    pipe = m["pipeline"]
    return type(pipe[-1]).__name__ if hasattr(pipe, "steps") else type(pipe).__name__


# ---------------------------------------------------------------- Tạo dòng đầu vào
def build_input(ref, district, ward, area, values, is_commercial) -> pd.DataFrame:
    """Tạo DataFrame 1 dòng chứa mọi cột mà các mô hình có thể dùng.

    Pipeline của scikit-learn chọn cột theo tên nên cột thừa không gây lỗi. Trường "Không rõ"
    (None) được điền trung vị theo quận và bật cờ *_missing = 1, giống bước tiền xử lý (src/preprocess.py).
    """
    row = {"district_name": district, "ward_name": ward or UNKNOWN_WARD, "area": float(area),
           "is_commercial": int(is_commercial), "name": ""}
    for col, val in values.items():
        missing = val is None
        row[col] = float(ref["medians"].loc[district, col]) if missing else float(val)
        row[f"{col}_missing"] = int(missing)
    df = ft.add_features(pd.DataFrame([row]), ref["keep"])   # district, log_area
    return ft.add_cluster_features(df)                       # log_ppm_quan


def predict_price(models, ref, X) -> tuple[float, str]:
    """Giá dự đoán (tỷ VNĐ) và nguồn dự đoán."""
    m = models["regressor"]
    if m is not None:
        pred = float(m["pipeline"].predict(X[m["features"]] if m["features"] else X)[0])
        if m["target"] == ft.TARGET_LOG:
            pred = float(np.exp(pred))
        return pred, _model_name(m)
    ppm = float(ref["ppm"].loc[X.loc[0, "district_name"]])
    return X.loc[0, "area"] * ppm / 1000, "Tạm: diện tích × giá/m² trung vị của quận"


def predict_class(models, X):
    """Phân khúc từ mô hình phân lớp: (nhãn, xác suất từng lớp hoặc None, tên mô hình)."""
    m = models["classifier"]
    if m is None:
        return None, None, None
    pipe = m["pipeline"]
    Xin = X[m["features"]] if m["features"] else X
    label = str(pipe.predict(Xin)[0])
    proba = None
    if hasattr(pipe, "predict_proba"):
        try:
            proba = pd.Series(pipe.predict_proba(Xin)[0], index=[str(c) for c in pipe.classes_])
            proba = proba.reindex([c for c in ft.CLASS_LABELS if c in proba.index])
        except Exception:
            proba = None
    return label, proba, _model_name(m)


def predict_cluster(models, X):
    """Cụm K-means đã đánh số lại (0 = rẻ nhất) và tên cụm."""
    m = models["kmeans"]
    if m is None:
        return None, None
    extra = m["extra"]
    feats = extra.get("features", ft.CLUSTER_FEATURES)
    raw = int(m["pipeline"].predict(X[feats])[0])
    c = int(extra.get("remap", {}).get(raw, raw))
    names = extra.get("names", ft.CLUSTER_NAMES)
    return c, names.get(c, f"Cụm {c}")


# ---------------------------------------------------------------- Giao diện
st.set_page_config(page_title="Dự đoán giá nhà Hà Nội", page_icon="🏠", layout="wide")
ref = load_reference()
models, errors = load_models()

st.title("Dự đoán giá nhà Hà Nội")
st.caption(
    f"BTL Khai phá dữ liệu – Trường ĐH Thủy Lợi. Dữ liệu: {vn(ref['n_train'], 0)} tin đăng bán nhà "
    "Hà Nội (06–08/2025, tập train) từ bộ tinixai/vietnam-real-estates."
)
if errors:
    st.warning(
        "Một số mô hình chưa sẵn sàng, app dùng phương án tạm cho phần đó:\n\n"
        + "\n".join(f"- {k}: {v}" for k, v in errors.items())
        + "\n\nTạo mô hình: `python src/train.py` và chạy notebook `06_phan_cum.ipynb`."
    )

# --- Thanh bên: nhập liệu
with st.sidebar:
    st.header("Thông tin căn nhà")
    default_d = ref["districts"].index("Cầu Giấy") if "Cầu Giấy" in ref["districts"] else 0
    district = st.selectbox("Quận/huyện", ref["districts"], index=default_d)
    # Chỉ hỏi phường khi có mô hình dùng ward_name (đặc trưng chung của features.py không có cột này)
    uses_ward = any(m is not None and "ward_name" in m["features"] for m in models.values())
    ward = UNKNOWN_WARD
    if uses_ward:
        ward = st.selectbox("Phường/xã (không bắt buộc)",
                            [UNKNOWN_WARD] + ref["wards"].get(district, []))
    area = st.number_input("Diện tích đất (m²)", min_value=AREA_RANGE[0], max_value=AREA_RANGE[1],
                           value=45.0, step=1.0, format="%.1f")
    values = {}
    defaults = {"floor_count": 5, "frontage_width": 4.0, "bedroom_count": 4, "bathroom_count": 4}
    for col, (label, unit, step, lo, hi) in OPTIONAL_FIELDS.items():
        c1, c2 = st.columns([3, 2])
        unknown = c2.checkbox("Không rõ", key=f"unk_{col}")
        med = ref["medians"].loc[district, col]
        val = c1.number_input(f"{label} ({unit})", min_value=lo, max_value=hi, step=step, format="%.1f" if isinstance(lo, float) else "%d",
                              value=type(lo)(defaults[col]), disabled=unknown, key=col,
                              help=f"Nếu không rõ, app điền trung vị của {district}: {vn(med, 1)} {unit}")
        values[col] = None if unknown else val
    is_com = st.checkbox("Nhà dùng để kinh doanh (CCMN, CHDV, khách sạn, tòa nhà, dòng tiền…)")
    st.caption("Kết quả cập nhật ngay khi thay đổi thông tin.")

X = build_input(ref, district, None if ward == UNKNOWN_WARD else ward, area, values, is_com)
price, reg_source = predict_price(models, ref, X)
cls_label, cls_proba, cls_source = predict_class(models, X)
seg_from_price = ft.price_to_class(price, ref["thresholds"])
cluster_id, cluster_name = predict_cluster(models, X)

if not AREA_COMMON[0] <= area <= AREA_COMMON[1]:
    st.info(f"Diện tích {vn(area, 0)} m² nằm ngoài khoảng phổ biến của dữ liệu "
            f"({vn(AREA_COMMON[0], 0)}–{vn(AREA_COMMON[1], 0)} m²), kết quả kém tin cậy hơn.")
if price <= 0:
    st.error("Mô hình cho giá ≤ 0 với đầu vào này (thường gặp ở hồi quy tuyến tính ngoài vùng dữ liệu).")
    price = float("nan")

tab_kq, tab_cum, tab_mh = st.tabs(["Kết quả dự đoán", "Các cụm nhà", "Thông tin mô hình"])

# --- Tab 1: kết quả
with tab_kq:
    k1, k2, k3 = st.columns(3)
    ppm_pred = price * 1000 / area
    ppm_district = float(ref["ppm"].loc[district])
    k1.metric("Giá dự đoán", f"{vn(price, 2)} tỷ VNĐ")
    k2.metric("Đơn giá dự đoán", f"{vn(ppm_pred, 1)} triệu/m²",
              delta=f"{vn((ppm_pred / ppm_district - 1) * 100, 1)}% so với trung vị quận",
              delta_color="off")
    k3.metric(f"Trung vị giá/m² {district}", f"{vn(ppm_district, 1)} triệu/m²")
    st.caption(f"Mô hình hồi quy: {reg_source}")

    st.subheader("Phân khúc giá")
    t1, t2 = ref["thresholds"]
    s1, s2 = st.columns(2)
    if cls_label is not None:
        s1.metric("Theo mô hình phân lớp", cls_label)
        s1.caption(f"Mô hình: {cls_source}")
        if cls_proba is not None:
            for lab, pr in cls_proba.items():
                s1.progress(float(pr), text=f"{lab}: {vn(pr * 100, 1)}%")
    else:
        s1.info("Chưa có mô hình phân lớp.")
    s2.metric("Theo giá dự đoán", seg_from_price)
    s2.caption(f"Ngưỡng (phân vị 33%/66% của train): Thấp ≤ {vn(t1, 2)} tỷ "
               f"< Trung bình ≤ {vn(t2, 2)} tỷ < Cao")
    if cls_label is not None and cls_label != seg_from_price:
        st.caption("Hai cách xác định phân khúc có thể khác nhau khi giá nằm gần ngưỡng.")

    st.subheader("Cụm K-means")
    if cluster_id is not None:
        st.metric("Thuộc cụm", f"{cluster_id}. {cluster_name}")
        if ref["profile"] is not None:
            p = ref["profile"].set_index("cluster").loc[cluster_id]
            st.write(
                f"Cụm này chiếm {vn(p['ty_le_tin'] * 100, 1)}% số tin; nhà điển hình "
                f"{vn(p['dien_tich'], 0)} m², {vn(p['so_tang'], 0)} tầng, mặt tiền "
                f"{vn(p['mat_tien'], 1)} m; giá trung vị {vn(p['gia_trung_vi_ty'], 2)} tỷ "
                f"({vn(p['gia_m2_trung_vi'], 1)} triệu/m²). Quận phổ biến: {p['quan_pho_bien']}."
            )
    else:
        st.info("Chưa có mô hình K-means (`models/kmeans.joblib`).")

    with st.expander("Dữ liệu đưa vào mô hình"):
        show = X.drop(columns=["name"]).T.rename(columns={0: "Giá trị"})
        st.dataframe(show.astype(str), width="stretch")

# --- Tab 2: hồ sơ cụm
with tab_cum:
    if ref["profile"] is not None:
        prof = ref["profile"].copy()
        prof["ty_le_tin"] = (prof["ty_le_tin"] * 100).map(lambda x: f"{vn(x, 1)}%")
        prof["ty_le_kinh_doanh"] = (prof["ty_le_kinh_doanh"] * 100).map(lambda x: f"{vn(x, 1)}%")
        prof = prof[["cluster", "ten_cum", "ty_le_tin", "dien_tich", "so_tang", "mat_tien",
                     "ty_le_kinh_doanh", "gia_trung_vi_ty", "gia_m2_trung_vi", "quan_pho_bien"]]
        prof = prof.rename(columns={
            "cluster": "Cụm", "ten_cum": "Tên cụm", "ty_le_tin": "Tỷ lệ tin",
            "dien_tich": "Diện tích (m²)", "so_tang": "Số tầng", "mat_tien": "Mặt tiền (m)",
            "ty_le_kinh_doanh": "Nhà kinh doanh", "gia_trung_vi_ty": "Giá (tỷ)",
            "gia_m2_trung_vi": "Giá/m² (triệu)", "quan_pho_bien": "Quận phổ biến",
        })
        st.dataframe(prof, hide_index=True, width="stretch")
        st.caption("Giá trị là trung vị trên tập train. Đặc trưng phân cụm không dùng giá của chính "
                   "căn nhà: " + ", ".join(ft.CLUSTER_FEATURES))
    else:
        st.info("Chưa có `reports/cluster_profile.csv`.")
    fig = os.path.join(ROOT, "reports", "figures", "06_pca_cum.png")
    if os.path.exists(fig):
        st.image(fig, caption="Các cụm chiếu lên 2 thành phần chính (PCA)", width=760)

# --- Tab 3: mô hình
with tab_mh:
    status = pd.DataFrame([
        {"Mô hình": "Hồi quy giá", "File": os.path.relpath(REGRESSOR_PATH, ROOT),
         "Trạng thái": "Đã nạp" if models["regressor"] else errors.get("regressor")},
        {"Mô hình": "Phân lớp phân khúc", "File": os.path.relpath(CLASSIFIER_PATH, ROOT),
         "Trạng thái": "Đã nạp" if models["classifier"] else errors.get("classifier")},
        {"Mô hình": "K-means", "File": os.path.relpath(KMEANS_PATH, ROOT),
         "Trạng thái": "Đã nạp" if models["kmeans"] else errors.get("kmeans")},
    ])
    st.dataframe(status, hide_index=True, width="stretch")
    if ref["results"] is not None:
        st.subheader("Kết quả đánh giá (reports/results.csv)")
        res = ref["results"]
        reg = res[res["task"] == "regression"][["model", "cv_mae", "cv_rmse", "cv_r2",
                                                "test_mae", "test_rmse", "test_r2", "data_rows"]]
        cls = res[res["task"] == "classification"][["model", "cv_accuracy", "cv_f1_weighted",
                                                    "test_accuracy", "test_f1_weighted", "data_rows"]]
        names = {"model": "Mô hình", "data_rows": "Số dòng", "cv_mae": "MAE (CV)",
                 "cv_rmse": "RMSE (CV)", "cv_r2": "R² (CV)", "test_mae": "MAE (test)",
                 "test_rmse": "RMSE (test)", "test_r2": "R² (test)", "cv_accuracy": "Accuracy (CV)",
                 "cv_f1_weighted": "F1 (CV)", "test_accuracy": "Accuracy (test)",
                 "test_f1_weighted": "F1 (test)"}
        st.markdown("**Hồi quy** (MAE, RMSE: tỷ VNĐ; CV: 5-fold trên tập train)")
        st.dataframe(reg.round(3).rename(columns=names), hide_index=True, width="stretch")
        st.markdown("**Phân lớp** (F1 có trọng số theo số mẫu mỗi lớp)")
        st.dataframe(cls.round(3).rename(columns=names), hide_index=True, width="stretch")
