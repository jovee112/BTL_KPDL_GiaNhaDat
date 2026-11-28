"""Cấu hình chung cho bộ test.

Chạy từ thư mục gốc dự án:
    pytest              # toàn bộ
    pytest -m "not slow"  # bỏ các test chạy lâu (huấn luyện mô hình nhỏ, giao diện app)
"""
import os
import sys
import warnings

import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("src", "app"):
    path = os.path.join(ROOT, sub)
    if path not in sys.path:
        sys.path.insert(0, path)

MODEL_FILES = ["best_regressor.joblib", "best_classifier.joblib", "kmeans.joblib"]


def models_ready() -> bool:
    return all(os.path.exists(os.path.join(ROOT, "models", f)) for f in MODEL_FILES)


requires_models = pytest.mark.skipif(
    not models_ready(),
    reason="Chưa có models/*.joblib – chạy python src/train.py và notebook 06 trước",
)


@pytest.fixture(scope="session")
def clean_df() -> pd.DataFrame:
    return pd.read_csv(os.path.join(ROOT, "data", "processed", "hanoi_clean.csv"))


@pytest.fixture(scope="session")
def split():
    import features as ft
    return ft.load_split()


@pytest.fixture(scope="session")
def app_module():
    """Nạp app/app.py như một module để test các hàm (Streamlit chạy ở chế độ bare)."""
    import logging
    logging.getLogger("streamlit").setLevel(logging.ERROR)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        import app as module
    return module
