"""Huấn luyện và đánh giá mô hình trên split dùng chung của TV2."""
import argparse
import os
from typing import Any

import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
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
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

matplotlib.use("Agg")
import matplotlib.pyplot as plt

if __package__:
    from .features import (
        CLASS_LABELS,
        FEATURE_COLS,
        TARGET_CLS,
        TARGET_REG,
        build_preprocessor,
        load_split,
        load_thresholds,
        price_to_class,
    )
else:
    from features import (
        CLASS_LABELS,
        FEATURE_COLS,
        TARGET_CLS,
        TARGET_REG,
        build_preprocessor,
        load_split,
        load_thresholds,
        price_to_class,
    )

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_PATH = os.path.join(ROOT, "reports", "results.csv")
CONFUSION_PATH = os.path.join(ROOT, "reports", "confusion_matrices.csv")
FIGURE_DIR = os.path.join(ROOT, "reports", "figures")
MODEL_DIR = os.path.join(ROOT, "models")

RANDOM_STATE = 42
CV_FOLDS = 5
# None = 5-fold CV trên toàn bộ train. CV trên mẫu 10.000 dòng chọn nhầm XGBoost, trong khi
# Random Forest tốt hơn hẳn khi học trên toàn bộ train (RF cần nhiều dữ liệu mới vượt lên).
DEFAULT_CV_SAMPLE_SIZE: int | None = None
TARGET_COLUMNS = [TARGET_REG, TARGET_CLS, *FEATURE_COLS]


def _validate_split(
    train: pd.DataFrame, test: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    required = set(TARGET_COLUMNS)
    for split_name, split in (("train", train), ("test", test)):
        missing = sorted(required - set(split.columns))
        if missing:
            raise ValueError(
                f"Thiếu cột trong {split_name}.csv: {', '.join(missing)}"
            )
        if split[list(required)].isna().any().any():
            raise ValueError(f"{split_name}.csv còn giá trị thiếu ở cột mô hình.")

    if set(train[TARGET_CLS].astype(str)) != set(CLASS_LABELS):
        raise ValueError("train.csv không có đủ ba phân khúc giá theo features.py.")
    if set(test[TARGET_CLS].astype(str)) != set(CLASS_LABELS):
        raise ValueError("test.csv không có đủ ba phân khúc giá theo features.py.")

    thresholds = load_thresholds()
    for split_name, split in (("train", train), ("test", test)):
        expected = price_to_class(split[TARGET_REG].to_numpy(), thresholds)
        if not np.array_equal(expected, split[TARGET_CLS].astype(str).to_numpy()):
            raise ValueError(
                f"Nhãn price_class trong {split_name}.csv không khớp "
                "ngưỡng trong reports/price_class_thresholds.csv."
            )
    return train, test


def _regression_model(model: Any) -> TransformedTargetRegressor:
    pipeline = Pipeline(
        [
            ("preprocessor", build_preprocessor(scale=True)),
            ("model", model),
        ]
    )
    return TransformedTargetRegressor(
        regressor=pipeline,
        func=np.log,
        inverse_func=np.exp,
    )


def _regression_models() -> dict[str, TransformedTargetRegressor]:
    from xgboost import XGBRegressor

    models = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(
            min_samples_leaf=2, random_state=RANDOM_STATE
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            min_samples_leaf=2,
            n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
        "XGBoost": XGBRegressor(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="reg:squarederror",
            eval_metric="rmse",
            tree_method="hist",
            n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
    }
    return {name: _regression_model(model) for name, model in models.items()}


def _classification_models() -> dict[str, Pipeline]:
    return {
        "ID3": Pipeline(
            [
                ("preprocessor", build_preprocessor(scale=False)),
                (
                    "model",
                    DecisionTreeClassifier(
                        criterion="entropy", random_state=RANDOM_STATE
                    ),
                ),
            ]
        ),
        "Naive Bayes": Pipeline(
            [
                ("preprocessor", build_preprocessor(scale=False)),
                ("model", MultinomialNB()),
            ]
        ),
        "KNN": Pipeline(
            [
                ("preprocessor", build_preprocessor(scale=True)),
                (
                    "model",
                    KNeighborsClassifier(
                        n_neighbors=5, weights="distance", n_jobs=-1
                    ),
                ),
            ]
        ),
    }


def _cv_sample(
    X: pd.DataFrame,
    y: pd.Series,
    max_rows: int | None,
    strata: pd.Series | None = None,
) -> tuple[pd.DataFrame, pd.Series]:
    if max_rows is None or len(y) <= max_rows:
        return X, y
    indices = np.arange(len(y))
    sample_indices, _ = train_test_split(
        indices,
        train_size=max_rows,
        random_state=RANDOM_STATE,
        stratify=strata,
    )
    return X.iloc[sample_indices], y.iloc[sample_indices]


def _regression_cv(
    estimator: TransformedTargetRegressor,
    X: pd.DataFrame,
    y: pd.Series,
    cv_sample_size: int | None,
) -> dict[str, float | int]:
    strata = pd.qcut(y, q=10, labels=False, duplicates="drop")
    X_cv, y_cv = _cv_sample(X, y, cv_sample_size, strata)

    def mae_scorer(model: Any, values: pd.DataFrame, target: pd.Series) -> float:
        return -mean_absolute_error(target, model.predict(values))

    def rmse_scorer(model: Any, values: pd.DataFrame, target: pd.Series) -> float:
        return -np.sqrt(mean_squared_error(target, model.predict(values)))

    scores = cross_validate(
        estimator,
        X_cv,
        y_cv,
        cv=KFold(n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_STATE),
        scoring={"mae": mae_scorer, "rmse": rmse_scorer, "r2": "r2"},
        n_jobs=1,
        error_score="raise",
    )
    return {
        "cv_mae": float(-scores["test_mae"].mean()),
        "cv_rmse": float(-scores["test_rmse"].mean()),
        "cv_r2": float(scores["test_r2"].mean()),
        "cv_rows": len(y_cv),
    }


def _classification_cv(
    estimator: Pipeline,
    X: pd.DataFrame,
    y: pd.Series,
    cv_sample_size: int | None,
) -> dict[str, float | int]:
    X_cv, y_cv = _cv_sample(X, y, cv_sample_size, y)
    if y_cv.value_counts().min() < CV_FOLDS:
        raise ValueError("Mỗi lớp cần ít nhất 5 mẫu để chạy 5-fold CV.")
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
        error_score="raise",
    )
    return {
        "cv_accuracy": float(scores["test_accuracy"].mean()),
        "cv_precision_weighted": float(scores["test_precision_weighted"].mean()),
        "cv_recall_weighted": float(scores["test_recall_weighted"].mean()),
        "cv_f1_weighted": float(scores["test_f1_weighted"].mean()),
        "cv_rows": len(y_cv),
    }


def _regression_results(
    train: pd.DataFrame,
    test: pd.DataFrame,
    cv_sample_size: int,
) -> tuple[list[dict[str, Any]], TransformedTargetRegressor, pd.Series]:
    X_train, X_test = train[FEATURE_COLS], test[FEATURE_COLS]
    y_train, y_test = train[TARGET_REG], test[TARGET_REG]
    rows = []
    fitted_models = {}
    predictions = {}

    for name, estimator in _regression_models().items():
        cv_metrics = _regression_cv(estimator, X_train, y_train, cv_sample_size)
        estimator.fit(X_train, y_train)
        prediction = pd.Series(estimator.predict(X_test), index=y_test.index)
        rows.append(
            {
                "task": "regression",
                "model": name,
                **cv_metrics,
                "test_mae": float(mean_absolute_error(y_test, prediction)),
                "test_rmse": float(np.sqrt(mean_squared_error(y_test, prediction))),
                "test_r2": float(r2_score(y_test, prediction)),
                "data_rows": len(train) + len(test),
                "train_rows": len(train),
                "test_rows": len(test),
            }
        )
        fitted_models[name] = estimator
        predictions[name] = prediction

    best_name = min(rows, key=lambda row: row["cv_mae"])["model"]
    return rows, fitted_models[best_name], predictions[best_name]


def _classification_results(
    train: pd.DataFrame,
    test: pd.DataFrame,
    cv_sample_size: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], Pipeline]:
    X_train, X_test = train[FEATURE_COLS], test[FEATURE_COLS]
    y_train = train[TARGET_CLS].astype(str)
    y_test = test[TARGET_CLS].astype(str)
    low_threshold, high_threshold = load_thresholds()
    rows = []
    confusion_rows = []
    fitted_models = {}

    for name, estimator in _classification_models().items():
        cv_metrics = _classification_cv(
            estimator, X_train, y_train, cv_sample_size
        )
        estimator.fit(X_train, y_train)
        prediction = estimator.predict(X_test)
        rows.append(
            {
                "task": "classification",
                "model": name,
                **cv_metrics,
                "test_accuracy": float(accuracy_score(y_test, prediction)),
                "test_precision_weighted": float(
                    precision_score(
                        y_test, prediction, average="weighted", zero_division=0
                    )
                ),
                "test_recall_weighted": float(
                    recall_score(
                        y_test, prediction, average="weighted", zero_division=0
                    )
                ),
                "test_f1_weighted": float(
                    f1_score(
                        y_test, prediction, average="weighted", zero_division=0
                    )
                ),
                "data_rows": len(train) + len(test),
                "train_rows": len(train),
                "test_rows": len(test),
                "low_price_threshold_billion": low_threshold,
                "high_price_threshold_billion": high_threshold,
            }
        )
        matrix = confusion_matrix(y_test, prediction, labels=CLASS_LABELS)
        confusion_rows.extend(
            {
                "model": name,
                "true_label": true_label,
                "predicted_label": predicted_label,
                "count": int(matrix[true_index, predicted_index]),
            }
            for true_index, true_label in enumerate(CLASS_LABELS)
            for predicted_index, predicted_label in enumerate(CLASS_LABELS)
        )
        fitted_models[name] = estimator

    best_name = max(
        rows, key=lambda row: (row["cv_f1_weighted"], row["cv_accuracy"])
    )["model"]
    return rows, confusion_rows, fitted_models[best_name]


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

    actual = test[TARGET_REG].reset_index(drop=True)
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


def _save_model(model, rows, metric, pick, target, filename) -> None:
    """Lưu dạng dict cho app/app.py; nén vì Random Forest trên toàn bộ train nặng ~300 MB."""
    bundle = {
        "pipeline": model,
        "features": FEATURE_COLS,
        "target": target,  # hồi quy: predict() đã đổi ngược về tỷ VNĐ
        "model_name": pick(rows, key=lambda row: row[metric])["model"],
    }
    joblib.dump(bundle, os.path.join(MODEL_DIR, filename), compress=3)


def _save_results(results: list[dict[str, Any]], tasks: set[str]) -> None:
    new_results = pd.DataFrame(results)
    if os.path.exists(RESULTS_PATH):
        previous = pd.read_csv(RESULTS_PATH)
        previous = previous[~previous["task"].isin(tasks)]
        new_results = pd.concat([previous, new_results], ignore_index=True)
    new_results.to_csv(RESULTS_PATH, index=False, encoding="utf-8-sig")


def run_experiments(
    task: str = "all",
    cv_sample_size: int | None = DEFAULT_CV_SAMPLE_SIZE,
) -> pd.DataFrame:
    """Đánh giá trên train/test đầy đủ; 5-fold CV dùng mẫu phân tầng của train."""
    if task not in {"all", "regression", "classification"}:
        raise ValueError("task phải là 'all', 'regression' hoặc 'classification'.")
    if cv_sample_size is not None and cv_sample_size < CV_FOLDS:
        raise ValueError(f"cv_sample_size phải từ {CV_FOLDS} trở lên.")

    train, test = _validate_split(*load_split())
    os.makedirs(FIGURE_DIR, exist_ok=True)
    os.makedirs(MODEL_DIR, exist_ok=True)
    tasks = {"regression", "classification"} if task == "all" else {task}
    results: list[dict[str, Any]] = []
    confusion_rows: list[dict[str, Any]] = []

    if "regression" in tasks:
        regression_rows, best_regressor, best_prediction = _regression_results(
            train, test, cv_sample_size
        )
        results.extend(regression_rows)
        _save_regression_figures(
            regression_rows, best_regressor, test, best_prediction
        )
        _save_model(best_regressor, regression_rows, "cv_mae", min, TARGET_REG,
                    "best_regressor.joblib")

    if "classification" in tasks:
        (
            classification_rows,
            confusion_rows,
            best_classifier,
        ) = _classification_results(train, test, cv_sample_size)
        results.extend(classification_rows)
        _save_classification_figures(classification_rows, confusion_rows)
        _save_model(best_classifier, classification_rows, "cv_f1_weighted", max,
                    TARGET_CLS, "best_classifier.joblib")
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

    _save_results(results, tasks)
    return pd.DataFrame(results)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--task",
        choices=["all", "regression", "classification"],
        default="all",
    )
    parser.add_argument(
        "--cv-sample-size",
        type=int,
        default=DEFAULT_CV_SAMPLE_SIZE,
        help="Số dòng train phân tầng tối đa dùng cho 5-fold CV (bỏ trống = toàn bộ train); "
        "mô hình vẫn fit toàn bộ train.",
    )
    args = parser.parse_args()

    results = run_experiments(
        task=args.task,
        cv_sample_size=args.cv_sample_size,
    )
    print(results.to_string(index=False))
    print(f"\nĐã lưu kết quả: {RESULTS_PATH}")
    print(f"Đã lưu biểu đồ: {FIGURE_DIR}")
    print(f"Đã lưu mô hình tốt nhất: {MODEL_DIR}")


if __name__ == "__main__":
    main()
