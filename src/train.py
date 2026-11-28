"""Huấn luyện và đánh giá mô hình hồi quy, phân lớp giá nhà."""
import argparse
import os
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data", "processed", "hanoi_clean.csv")
RESULTS_PATH = os.path.join(ROOT, "reports", "results.csv")
CONFUSION_PATH = os.path.join(ROOT, "reports", "confusion_matrices.csv")
MODEL_DIR = os.path.join(ROOT, "models")

TARGET = "price_billion"
NUMERIC_FEATURES = [
    "area",
    "floor_count",
    "frontage_width",
    "bedroom_count",
    "bathroom_count",
    "floor_count_missing",
    "frontage_width_missing",
    "bedroom_count_missing",
    "bathroom_count_missing",
]
CATEGORICAL_FEATURES = ["district_name", "ward_name"]
CLASS_LABELS = ["Thấp", "Trung bình", "Cao"]
RANDOM_STATE = 42
CV_FOLDS = 5


def _preprocessor(scale: str = "standard") -> ColumnTransformer:
    """Tạo mã hóa chung cho thuộc tính số và phân loại."""
    if scale == "minmax":
        numeric_scaler = MinMaxScaler()
    else:
        numeric_scaler = StandardScaler()

    numeric = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", numeric_scaler),
        ]
    )
    categorical = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        [
            ("numeric", numeric, NUMERIC_FEATURES),
            ("categorical", categorical, CATEGORICAL_FEATURES),
        ]
    )


def _regression_models() -> dict[str, Pipeline]:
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
    return {
        name: Pipeline([("preprocessor", _preprocessor()), ("model", model)])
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


def _load_features(data_path: str) -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(data_path)
    required = [TARGET, *NUMERIC_FEATURES, *CATEGORICAL_FEATURES]
    missing = sorted(set(required) - set(df.columns))
    if missing:
        raise ValueError(f"Thiếu cột bắt buộc trong dữ liệu: {', '.join(missing)}")

    # Chỉ lấy danh sách đặc trưng đã duyệt, không đưa tên tin hay giá/m² vào mô hình.
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES].copy()
    y = pd.to_numeric(df[TARGET], errors="coerce")
    valid = y.notna()
    return X.loc[valid].reset_index(drop=True), y.loc[valid].reset_index(drop=True)


def _cv_sample(
    X: pd.DataFrame,
    y: pd.Series,
    max_rows: int,
    stratify: bool,
) -> tuple[pd.DataFrame, pd.Series]:
    if len(y) <= max_rows:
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
    estimator: Pipeline, X: pd.DataFrame, y: pd.Series, cv_sample_size: int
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
    estimator: Pipeline, X: pd.DataFrame, y: pd.Series, cv_sample_size: int
) -> dict[str, float | int]:
    X_cv, y_cv = _cv_sample(X, y, cv_sample_size, stratify=True)
    if y_cv.value_counts().min() < CV_FOLDS:
        raise ValueError("Mỗi lớp cần ít nhất 5 mẫu để chạy 5-fold cross-validation.")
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


def _classify_prices(
    y_train_price: pd.Series, y_test_price: pd.Series
) -> tuple[pd.Series, pd.Series, tuple[float, float]]:
    lower, upper = y_train_price.quantile([1 / 3, 2 / 3]).tolist()
    if not lower < upper:
        raise ValueError("Không thể tạo 3 phân khúc: các ngưỡng phân vị bị trùng.")
    bins = [-np.inf, lower, upper, np.inf]
    y_train = pd.cut(
        y_train_price, bins=bins, labels=CLASS_LABELS, include_lowest=True
    ).astype(str)
    y_test = pd.cut(
        y_test_price, bins=bins, labels=CLASS_LABELS, include_lowest=True
    ).astype(str)
    return y_train, y_test, (float(lower), float(upper))


def _evaluate_regression(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    cv_sample_size: int,
) -> tuple[list[dict[str, Any]], Pipeline]:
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
    return rows, fitted_models[best_name]


def _evaluate_classification(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    cv_sample_size: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], Pipeline]:
    rows = []
    confusion_rows = []
    fitted_models = {}
    for name, estimator in _classification_models().items():
        cv_metrics = _classification_cv(estimator, X_train, y_train, cv_sample_size)
        estimator.fit(X_train, y_train)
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
    return rows, confusion_rows, fitted_models[best_name]


def run_experiments(
    task: str = "all",
    data_path: str = DATA_PATH,
    max_rows: int | None = None,
    cv_sample_size: int = 10_000,
) -> pd.DataFrame:
    """Chạy mô hình; `max_rows` dùng để thử nhanh trên mẫu dữ liệu sạch."""
    if task not in {"all", "regression", "classification"}:
        raise ValueError("task phải là 'all', 'regression' hoặc 'classification'.")
    if cv_sample_size < CV_FOLDS:
        raise ValueError(f"cv_sample_size phải từ {CV_FOLDS} trở lên.")

    X, y = _load_features(data_path)
    if max_rows is not None:
        if max_rows < 10:
            raise ValueError("max_rows phải từ 10 trở lên.")
        if len(y) > max_rows:
            sampled = X.assign(_target=y).sample(
                n=max_rows, random_state=RANDOM_STATE
            )
            y = sampled.pop("_target").reset_index(drop=True)
            X = sampled.reset_index(drop=True)

    X_train, X_test, y_train_price, y_test_price = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE
    )

    results: list[dict[str, Any]] = []
    confusion_rows: list[dict[str, Any]] = []
    models_to_save: dict[str, Pipeline] = {}
    tasks = ["regression", "classification"] if task == "all" else [task]

    if "regression" in tasks:
        regression_rows, best_regressor = _evaluate_regression(
            X_train, X_test, y_train_price, y_test_price, cv_sample_size
        )
        results.extend(regression_rows)
        models_to_save["best_regressor.joblib"] = best_regressor

    if "classification" in tasks:
        y_train_class, y_test_class, thresholds = _classify_prices(
            y_train_price, y_test_price
        )
        classification_rows, confusion, best_classifier = _evaluate_classification(
            X_train, X_test, y_train_class, y_test_class, cv_sample_size
        )
        for row in classification_rows:
            row["low_price_threshold_billion"] = thresholds[0]
            row["high_price_threshold_billion"] = thresholds[1]
        results.extend(classification_rows)
        confusion_rows.extend(confusion)
        models_to_save["best_classifier.joblib"] = best_classifier

    for row in results:
        row["data_rows"] = len(y)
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
    for filename, model in models_to_save.items():
        joblib.dump(model, os.path.join(MODEL_DIR, filename))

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
        "--data",
        default=DATA_PATH,
        help="CSV dữ liệu sạch (mặc định: data/processed/hanoi_clean.csv)",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        help="giới hạn số dòng để thử nhanh; bỏ trống để dùng toàn bộ dữ liệu",
    )
    parser.add_argument(
        "--cv-sample-size",
        type=int,
        default=10_000,
        help="số dòng tối đa dùng cho 5-fold CV để kiểm soát thời gian chạy",
    )
    args = parser.parse_args()

    results = run_experiments(
        task=args.task,
        data_path=args.data,
        max_rows=args.max_rows,
        cv_sample_size=args.cv_sample_size,
    )
    print(results.to_string(index=False))
    print(f"\nĐã lưu kết quả: {RESULTS_PATH}")
    print(f"Đã lưu mô hình tốt nhất trong: {MODEL_DIR}")


if __name__ == "__main__":
    main()
