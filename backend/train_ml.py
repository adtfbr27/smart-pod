"""Train and benchmark dispatch-time delay prediction classifiers."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from backend.config import BENCHMARK_PATH, DATASET_PATH, MODEL_PATH

FEATURE_COLS: list[str] = [
    "distance_km",
    "departure_hour",
    "is_rush_hour",
    "weather_code",
    "courier_avg_speed_kmh",
    "package_weight_kg",
]
TARGET_COL: str = "target_delayed"

FEATURE_LABELS: dict[str, str] = {
    "distance_km": "Planned Route Distance (km)",
    "departure_hour": "Departure Hour",
    "is_rush_hour": "Rush Hour Flag",
    "weather_code": "Weather Condition",
    "courier_avg_speed_kmh": "Courier Avg Speed (km/h)",
    "package_weight_kg": "Package Weight (kg)",
}


def train_and_evaluate() -> dict[str, Any]:
    """Train RF, DT, and LR models on dispatch-time features and save artifacts."""
    df = pd.read_csv(DATASET_PATH)
    X = df[FEATURE_COLS]
    y = df[TARGET_COL].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    models: dict[str, Any] = {
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=8,
            min_samples_leaf=2,
            random_state=42,
            class_weight="balanced",
        ),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=6,
            min_samples_leaf=4,
            random_state=42,
            class_weight="balanced",
        ),
        "Logistic Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "lr",
                    LogisticRegression(
                        max_iter=1000,
                        random_state=42,
                        class_weight="balanced",
                    ),
                ),
            ]
        ),
    }

    comparison: dict[str, dict[str, Any]] = {}
    trained_rf: RandomForestClassifier | None = None

    for name, model in models.items():
        cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="accuracy")
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]
        cm = confusion_matrix(y_test, y_pred).tolist()

        comparison[name] = {
            "accuracy": round(float(accuracy_score(y_test, y_pred) * 100.0), 2),
            "precision": round(float(precision_score(y_test, y_pred, zero_division=0) * 100.0), 2),
            "recall": round(float(recall_score(y_test, y_pred, zero_division=0) * 100.0), 2),
            "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0) * 100.0), 2),
            "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
            "cv_accuracy_mean": round(float(np.mean(cv_scores) * 100.0), 2),
            "cv_accuracy_std": round(float(np.std(cv_scores) * 100.0), 2),
            "confusion_matrix": cm,
        }

        if name == "Random Forest":
            trained_rf = model

    assert trained_rf is not None

    raw_importances = trained_rf.feature_importances_
    feature_importance_pct: dict[str, float] = {
        col: round(float(imp * 100.0), 2)
        for col, imp in sorted(
            zip(FEATURE_COLS, raw_importances), key=lambda pair: pair[1], reverse=True
        )
    }

    benchmark_payload: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset_path": DATASET_PATH.name,
        "dataset_size": int(len(df)),
        "train_set_size": int(len(X_train)),
        "test_set_size": int(len(X_test)),
        "delayed_count": int(y.sum()),
        "delayed_prevalence_pct": round(float(y.mean() * 100.0), 2),
        "test_delayed_count": int(y_test.sum()),
        "test_on_time_count": int((y_test == 0).sum()),
        "feature_cols": FEATURE_COLS,
        "feature_labels": FEATURE_LABELS,
        "primary_model": "Random Forest",
        "model_comparison": comparison,
        "feature_importance": feature_importance_pct,
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": trained_rf,
            "feature_cols": FEATURE_COLS,
            "feature_labels": FEATURE_LABELS,
            "model_name": "Random Forest",
            "trained_at": benchmark_payload["generated_at"],
        },
        MODEL_PATH,
    )
    BENCHMARK_PATH.write_text(json.dumps(benchmark_payload, indent=2), encoding="utf-8")

    print("=== Smart PoD ML Benchmark (Reproducible Dispatch-Time Run) ===")
    print(f"Dataset: {DATASET_PATH.name} ({len(df)} rows | delayed={y.sum()} / {benchmark_payload['delayed_prevalence_pct']}%)")
    print(f"Split: train={len(X_train)}, test={len(X_test)} (delayed={int(y_test.sum())}, on_time={int((y_test == 0).sum())})")
    for name, m in comparison.items():
        print(
            f"- {name:20s} | Acc={m['accuracy']:6.2f}% | Prec={m['precision']:6.2f}% "
            f"| Rec={m['recall']:6.2f}% | F1={m['f1_score']:6.2f}% | AUC={m['roc_auc']:.4f} "
            f"| 5-Fold CV={m['cv_accuracy_mean']:.2f} +/- {m['cv_accuracy_std']:.2f}%"
        )
    print("RF Feature Importance (%):")
    for col, pct in feature_importance_pct.items():
        print(f"  - {col:22s}: {pct:5.2f}%")
    print(f"Saved model     -> {MODEL_PATH}")
    print(f"Saved benchmark -> {BENCHMARK_PATH}")
    return benchmark_payload


if __name__ == "__main__":
    train_and_evaluate()
