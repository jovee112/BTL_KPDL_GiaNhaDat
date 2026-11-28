"""Huấn luyện và đánh giá mô hình hồi quy, phân lớp giá nhà.

Cách chạy (từ thư mục gốc dự án, sau khi đã chạy src/features.py):
    python src/train.py                  # toàn bộ train/test
    python src/train.py --max-rows 5000  # thử nhanh

Dùng chung tập train/test và ngưỡng phân khúc của src/features.py (TV2):
  - Đầu vào : data/processed/train.csv, test.csv (80/20, random_state=42)
  - Hồi quy : học trên ln(giá) qua TransformedTargetRegressor, dự đoán và đánh giá theo tỷ VNĐ
  - Phân lớp: nhãn price_class có sẵn (ngưỡng phân vị 33%/66% của train)
  - Đầu ra  : reports/results.csv, reports/confusion_matrices.csv,
              models/best_regressor.joblib, models/best_classifier.joblib
              (dict {"pipeline", "features", "target", "model_name"}, đọc trong app/app.py)
"""
import argparse
import os
import sys
from typing import Any

import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn import config_context
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
)
from sklearn.model_selection import (
    KFold,
    StratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import features as ft  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = ft.ROOT
RESULTS_PATH = os.path.join(ROOT, "reports", "results.csv")
CONFUSION_PATH = os.path.join(ROOT, "reports", "confusion_matrices.csv")
FIGURE_DIR = os.path.join(ROOT, "reports", "figures")
MODEL_DIR = os.path.join(ROOT, "models")

TARGET = ft.TARGET_REG          # price_billion (tỷ VNĐ)
TARGET_CLASS = ft.TARGET_CLS    # price_class (Thấp / Trung bình / Cao)
# Đặc trưng của features.py + phường: thêm ward_name giảm MAE của Random Forest từ 3,73 xuống 3,41 tỷ
NUMERIC_FEATURES = ft.NUM_FEATURES        # log_area, số tầng, mặt tiền, số phòng
FLAG_FEATURES = ft.FLAG_FEATURES          # cờ *_missing, is_commercial
CATEGORICAL_FEATURES = ft.CAT_FEATURES + ["ward_name"]
FEATURES = NUMERIC_FEATURES + FLAG_FEATURES + CATEGORICAL_FEATURES
CLASS_LABELS = ft.CLASS_LABELS
RANDOM_STATE = ft.RANDOM_STATE
CV_FOLDS = 5
PAIRWISE_WORKING_MEMORY_MB = 64


def _preprocessor(scale: str = "standard") -> ColumnTransformer:
    """Chuẩn hóa cột số, giữ nguyên cờ 0/1, one-hot quận và phường (dữ liệu sạch không còn NaN)."""
    numeric_scaler = MinMaxScaler() if scale == "minmax" else StandardScaler()
    return ColumnTransformer(
        [
            ("numeric", numeric_scaler, NUMERIC_FEATURES),
            ("flag", "passthrough", FLAG_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )


def _regression_models() -> dict[str, TransformedTargetRegressor]:
    from xgboost import XGBRegressor

    models = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(
            random_state=RANDOM_STATE, min_samples_leaf=2
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            min_samples_leaf=2,
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),
        "XGBoost": XGBRegressor(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="reg:squarederror",
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),
    }
    # Học trên ln(giá) vì giá lệch phải mạnh (skew = 11,1); predict() trả về tỷ VNĐ nên
    # MAE/RMSE/R² và app dùng trực tiếp được. Linear Regression: R² test 0,57 -> 0,77.
    return {
        name: TransformedTargetRegressor(
            regressor=Pipeline([("preprocessor", _preprocessor()), ("model", model)]),
            func=np.log,
            inverse_func=np.exp,
        )
        for name, model in models.items()
    }


def _classification_models() -> dict[str, Pipeline]:
    models = {
        "ID3": (
            DecisionTreeClassifier(
                criterion="entropy", random_state=RANDOM_STATE
            ),
            _preprocessor(),
        ),
        "Naive Bayes": (MultinomialNB(), _preprocessor(scale="minmax")),
        "KNN": (
            KNeighborsClassifier(n_neighbors=5, weights="distance", n_jobs=-1),
            _preprocessor(),
        ),
    }
    return {
        name: Pipeline([("preprocessor", preprocessor), ("model", model)])
        for name, (model, preprocessor) in models.items()
    }


def _load_split(max_rows: int | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Đọc train/test của features.py; `max_rows` lấy mẫu giữ tỉ lệ 80/20 để thử nhanh."""
    train, test = ft.load_split()
    required = [TARGET, TARGET_CLASS, *FEATURES]
    for name, df in (("train", train), ("test", test)):
        missing = sorted(set(required) - set(df.columns))
        if missing:
            raise ValueError(
                f"{name}.csv thiếu cột {', '.join(missing)}; hãy chạy lại src/features.py."
            )
    if max_rows is not None:
        if max_rows < 10:
            raise ValueError("max_rows phải từ 10 trở lên.")
        n_test = max(2, round(max_rows * ft.TEST_SIZE))
        train = train.sample(n=min(len(train), max_rows - n_test), random_state=RANDOM_STATE)
        test = test.sample(n=min(len(test), n_test), random_state=RANDOM_STATE)
    return train.reset_index(drop=True), test.reset_index(drop=True)


def _cv_sample(
    X: pd.DataFrame,
    y: pd.Series,
    max_rows: int | None,
    stratify: bool,
) -> tuple[pd.DataFrame, pd.Series]:
    if max_rows is None or len(y) <= max_rows:
        return X, y
    indices = np.arange(len(y))
    sample_indices, _ = train_test_split(
        indices,
        train_size=max_rows,
        random_state=RANDOM_STATE,
        stratify=y if stratify else None,
    )
    return X.iloc[sample_indices], y.iloc[sample_indices]


def _regression_cv(
    estimator: Pipeline, X: pd.DataFrame, y: pd.Series, cv_sample_size: int | None
) -> dict[str, float | int]:
    X_cv, y_cv = _cv_sample(X, y, cv_sample_size, stratify=False)
    scores = cross_validate(
        estimator,
        X_cv,
        y_cv,
        cv=KFold(n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_STATE),
        scoring={
            "mae": "neg_mean_absolute_error",
            "rmse": "neg_root_mean_squared_error",
            "r2": "r2",
        },
        n_jobs=1,
    )
    return {
        "cv_mae": float(-scores["test_mae"].mean()),
        "cv_rmse": float(-scores["test_rmse"].mean()),
        "cv_r2": float(scores["test_r2"].mean()),
        "cv_rows": len(y_cv),
    }


def _classification_cv(
    estimator: Pipeline, X: pd.DataFrame, y: pd.Series, cv_sample_size: int | None
) -> dict[str, float | int]:
    X_cv, y_cv = _cv_sample(X, y, cv_sample_size, stratify=True)
    if y_cv.value_counts().min() < CV_FOLDS:
        raise ValueError("Mỗi lớp cần ít nhất 5 mẫu để chạy 5-fold cross-validation.")
    with config_context(working_memory=PAIRWISE_WORKING_MEMORY_MB):
        scores = cross_validate(
            estimator,
            X_cv,
            y_cv,
            cv=StratifiedKFold(
                n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_STATE
            ),
            scoring={
                "accuracy": "accuracy",
                "precision_weighted": "precision_weighted",
                "recall_weighted": "recall_weighted",
                "f1_weighted": "f1_weighted",
            },
            n_jobs=1,
        )
    return {
        "cv_accuracy": float(scores["test_accuracy"].mean()),
        "cv_precision_weighted": float(scores["test_precision_weighted"].mean()),
        "cv_recall_weighted": float(scores["test_recall_weighted"].mean()),
        "cv_f1_weighted": float(scores["test_f1_weighted"].mean()),
        "cv_rows": len(y_cv),
    }


def _evaluate_regression(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    cv_sample_size: int | None,
) -> tuple[list[dict[str, Any]], str, TransformedTargetRegressor]:
    rows = []
    fitted_models = {}
    for name, estimator in _regression_models().items():
        cv_metrics = _regression_cv(estimator, X_train, y_train, cv_sample_size)
        estimator.fit(X_train, y_train)
        prediction = estimator.predict(X_test)
        row = {
            "task": "regression",
            "model": name,
            **cv_metrics,
            "test_mae": float(mean_absolute_error(y_test, prediction)),
            "test_rmse": float(np.sqrt(mean_squared_error(y_test, prediction))),
            "test_r2": float(r2_score(y_test, prediction)),
        }
        rows.append(row)
        fitted_models[name] = estimator

    best_name = min(rows, key=lambda row: row["cv_mae"])["model"]
    return rows, best_name, fitted_models[best_name]


def _evaluate_classification(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    cv_sample_size: int | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str, Pipeline]:
    rows = []
    confusion_rows = []
    fitted_models = {}
    for name, estimator in _classification_models().items():
        cv_metrics = _classification_cv(estimator, X_train, y_train, cv_sample_size)
        estimator.fit(X_train, y_train)
        with config_context(working_memory=PAIRWISE_WORKING_MEMORY_MB):
            prediction = estimator.predict(X_test)
        row = {
            "task": "classification",
            "model": name,
            **cv_metrics,
            "test_accuracy": float(accuracy_score(y_test, prediction)),
            "test_precision_weighted": float(
                precision_score(y_test, prediction, average="weighted", zero_division=0)
            ),
            "test_recall_weighted": float(
                recall_score(y_test, prediction, average="weighted", zero_division=0)
            ),
            "test_f1_weighted": float(
                f1_score(y_test, prediction, average="weighted", zero_division=0)
            ),
        }
        rows.append(row)
        matrix = confusion_matrix(y_test, prediction, labels=CLASS_LABELS)
        for true_index, true_label in enumerate(CLASS_LABELS):
            for predicted_index, predicted_label in enumerate(CLASS_LABELS):
                confusion_rows.append(
                    {
                        "model": name,
                        "true_label": true_label,
                        "predicted_label": predicted_label,
                        "count": int(matrix[true_index, predicted_index]),
                    }
                )
        fitted_models[name] = estimator

    best_name = max(
        rows,
        key=lambda row: (row["cv_f1_weighted"], row["cv_accuracy"]),
    )["model"]
    return rows, confusion_rows, best_name, fitted_models[best_name]


def _save_regression_figures(
    results: list[dict[str, Any]],
    best_model: TransformedTargetRegressor,
    test: pd.DataFrame,
    prediction: pd.Series,
) -> None:
    names = [row["model"] for row in results]
    metrics = [
        ("test_mae", "MAE (tỷ VNĐ)", "04_mae.png"),
        ("test_rmse", "RMSE (tỷ VNĐ)", "04_rmse.png"),
        ("test_r2", "R²", "04_r2.png"),
    ]
    for metric, title, filename in metrics:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        values = [row[metric] for row in results]
        bars = ax.bar(names, values, color="#4472C4")
        ax.set_title(f"So sánh mô hình hồi quy – {title}")
        ax.set_ylabel(title)
        ax.tick_params(axis="x", rotation=18)
        if metric == "test_r2":
            ax.set_ylim(min(0, min(values) - 0.05), 1)
        for bar, value in zip(bars, values):
            ax.annotate(
                f"{value:.3f}",
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                fontsize=8,
            )
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURE_DIR, filename), dpi=150)
        plt.close(fig)

    actual = test[TARGET].reset_index(drop=True)
    predicted = prediction.reset_index(drop=True)
    sample = pd.DataFrame({"actual": actual, "predicted": predicted}).sample(
        n=min(5000, len(actual)), random_state=RANDOM_STATE
    )
    upper = float(max(sample["actual"].max(), sample["predicted"].max()))
    lower = float(min(sample["actual"].min(), sample["predicted"].min()))
    fig, ax = plt.subplots(figsize=(6.5, 6))
    ax.scatter(sample["actual"], sample["predicted"], alpha=0.25, s=12)
    ax.plot([lower, upper], [lower, upper], color="red", linestyle="--")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Giá thực tế (tỷ VNĐ)")
    ax.set_ylabel("Giá dự đoán (tỷ VNĐ)")
    ax.set_title("Giá thực tế và dự đoán – mô hình hồi quy tốt nhất")
    ax.text(
        0.04,
        0.96,
        type(best_model.regressor_.named_steps["model"]).__name__,
        transform=ax.transAxes,
        va="top",
    )
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURE_DIR, "04_gia_thuc_te_du_doan.png"),
        dpi=150,
    )
    plt.close(fig)


def _save_classification_figures(
    results: list[dict[str, Any]],
    confusion_rows: list[dict[str, Any]],
) -> None:
    metrics = [
        ("test_accuracy", "Accuracy"),
        ("test_precision_weighted", "Precision"),
        ("test_recall_weighted", "Recall"),
        ("test_f1_weighted", "F1"),
    ]
    names = [row["model"] for row in results]
    positions = np.arange(len(names))
    width = 0.19
    fig, ax = plt.subplots(figsize=(9, 5))
    for index, (column, label) in enumerate(metrics):
        values = [row[column] for row in results]
        bars = ax.bar(
            positions + (index - 1.5) * width,
            values,
            width,
            label=label,
        )
        ax.bar_label(bars, fmt="%.2f", fontsize=7, padding=1)
    ax.set_xticks(positions, names)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Điểm số")
    ax.set_title("So sánh mô hình phân lớp trên tập test")
    ax.legend(ncols=4)
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURE_DIR, "05_so_sanh_mo_hinh.png"),
        dpi=150,
    )
    plt.close(fig)

    best_name = max(
        results, key=lambda row: (row["cv_f1_weighted"], row["cv_accuracy"])
    )["model"]
    best_matrix = pd.DataFrame(
        [
            [
                next(
                    row["count"]
                    for row in confusion_rows
                    if row["model"] == best_name
                    and row["true_label"] == true_label
                    and row["predicted_label"] == predicted_label
                )
                for predicted_label in CLASS_LABELS
            ]
            for true_label in CLASS_LABELS
        ],
        index=CLASS_LABELS,
        columns=CLASS_LABELS,
    )
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    image = ax.imshow(best_matrix.to_numpy(), cmap="Blues")
    ax.set_xticks(range(len(CLASS_LABELS)), CLASS_LABELS)
    ax.set_yticks(range(len(CLASS_LABELS)), CLASS_LABELS)
    ax.set_xlabel("Nhãn dự đoán")
    ax.set_ylabel("Nhãn thực tế")
    ax.set_title(f"Ma trận nhầm lẫn – {best_name}")
    midpoint = best_matrix.to_numpy().max() / 2
    for row_index in range(len(CLASS_LABELS)):
        for column_index in range(len(CLASS_LABELS)):
            value = best_matrix.iat[row_index, column_index]
            ax.text(
                column_index,
                row_index,
                f"{value:,}",
                ha="center",
                va="center",
                color="white" if value > midpoint else "black",
            )
    fig.colorbar(image, ax=ax, label="Số tin")
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURE_DIR, "05_ma_tran_nham_lan.png"),
        dpi=150,
    )
    plt.close(fig)


def run_experiments(
    task: str = "all",
    max_rows: int | None = None,
    cv_sample_size: int | None = None,
) -> pd.DataFrame:
    """Chạy mô hình trên train/test của features.py; `max_rows` dùng để thử nhanh."""
    if task not in {"all", "regression", "classification"}:
        raise ValueError("task phải là 'all', 'regression' hoặc 'classification'.")
    # Mặc định CV trên toàn bộ train: CV trên mẫu 10.000 dòng chọn nhầm XGBoost
    # (Random Forest cần nhiều dữ liệu hơn mới vượt lên, test MAE 3,42 so với 4,20 tỷ).
    if cv_sample_size is not None and cv_sample_size < CV_FOLDS:
        raise ValueError(f"cv_sample_size phải từ {CV_FOLDS} trở lên.")

    train, test = _load_split(max_rows)
    os.makedirs(FIGURE_DIR, exist_ok=True)
    # Chỉ lấy danh sách đặc trưng đã duyệt, không đưa tên tin hay giá/m² vào mô hình.
    X_train, X_test = train[FEATURES], test[FEATURES]
    y_train_price, y_test_price = train[TARGET], test[TARGET]

    results: list[dict[str, Any]] = []
    confusion_rows: list[dict[str, Any]] = []
    models_to_save: dict[str, dict[str, Any]] = {}
    tasks = ["regression", "classification"] if task == "all" else [task]

    if "regression" in tasks:
        regression_rows, best_name, best_regressor = _evaluate_regression(
            X_train, X_test, y_train_price, y_test_price, cv_sample_size
        )
        results.extend(regression_rows)
        best_prediction = pd.Series(
            best_regressor.predict(X_test), index=y_test_price.index
        )
        _save_regression_figures(
            regression_rows, best_regressor, test, best_prediction
        )
        models_to_save["best_regressor.joblib"] = {
            "pipeline": best_regressor,
            "features": FEATURES,
            "target": TARGET,           # predict() đã đổi ngược về tỷ VNĐ
            "model_name": best_name,
        }

    if "classification" in tasks:
        thresholds = ft.load_thresholds()
        y_train_class, y_test_class = train[TARGET_CLASS], test[TARGET_CLASS]
        classification_rows, confusion, best_name, best_classifier = _evaluate_classification(
            X_train, X_test, y_train_class, y_test_class, cv_sample_size
        )
        for row in classification_rows:
            row["low_price_threshold_billion"] = thresholds[0]
            row["high_price_threshold_billion"] = thresholds[1]
        results.extend(classification_rows)
        confusion_rows.extend(confusion)
        _save_classification_figures(classification_rows, confusion)
        models_to_save["best_classifier.joblib"] = {
            "pipeline": best_classifier,
            "features": FEATURES,
            "target": TARGET_CLASS,
            "model_name": best_name,
            "thresholds": thresholds,
        }

    for row in results:
        row["data_rows"] = len(y_train_price) + len(y_test_price)
        row["train_rows"] = len(y_train_price)
        row["test_rows"] = len(y_test_price)

    current_results = pd.DataFrame(results)
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    if os.path.exists(RESULTS_PATH):
        previous = pd.read_csv(RESULTS_PATH)
        previous = previous[~previous["task"].isin(tasks)]
        current_results = pd.concat([previous, current_results], ignore_index=True)
    current_results.to_csv(RESULTS_PATH, index=False, encoding="utf-8-sig")

    if confusion_rows:
        new_confusion = pd.DataFrame(confusion_rows)
        if os.path.exists(CONFUSION_PATH):
            previous_confusion = pd.read_csv(CONFUSION_PATH)
            previous_confusion = previous_confusion[
                ~previous_confusion["model"].isin(
                    new_confusion["model"].drop_duplicates()
                )
            ]
            new_confusion = pd.concat(
                [previous_confusion, new_confusion], ignore_index=True
            )
        new_confusion.to_csv(CONFUSION_PATH, index=False, encoding="utf-8-sig")

    os.makedirs(MODEL_DIR, exist_ok=True)
    for filename, bundle in models_to_save.items():
        # compress=3: Random Forest trên toàn bộ dữ liệu nặng ~300 MB nếu không nén
        joblib.dump(bundle, os.path.join(MODEL_DIR, filename), compress=3)

    return pd.DataFrame(results)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--task",
        choices=["all", "regression", "classification"],
        default="all",
        help="loại bài toán cần chạy",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        help="giới hạn tổng số dòng train+test để thử nhanh; bỏ trống để dùng toàn bộ",
    )
    parser.add_argument(
        "--cv-sample-size",
        type=int,
        default=None,
        help="số dòng tối đa của train dùng cho 5-fold CV (bỏ trống = toàn bộ train)",
    )
    args = parser.parse_args()

    results = run_experiments(
        task=args.task,
        max_rows=args.max_rows,
        cv_sample_size=args.cv_sample_size,
    )
    print(results.to_string(index=False))
    print(f"\nĐã lưu kết quả: {RESULTS_PATH}")
    print(f"Đã lưu mô hình tốt nhất trong: {MODEL_DIR}")


if __name__ == "__main__":
    main()
