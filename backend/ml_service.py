"""Runtime inference helper for Random Forest delivery delay prediction."""

from __future__ import annotations

import json
from typing import Any

import joblib
import pandas as pd

from backend.config import BENCHMARK_PATH, MODEL_PATH


class MLDelayService:
    """Loads the trained Random Forest bundle and serves delay risk predictions."""

    def __init__(self) -> None:
        self.bundle: dict[str, Any] | None = None
        self.benchmark: dict[str, Any] | None = None

    @property
    def is_loaded(self) -> bool:
        return self.bundle is not None

    def load(self) -> bool:
        """Load model artifact and benchmark metadata from disk if present."""
        if MODEL_PATH.exists():
            self.bundle = joblib.load(MODEL_PATH)
        else:
            self.bundle = None

        if BENCHMARK_PATH.exists():
            self.benchmark = json.loads(BENCHMARK_PATH.read_text(encoding="utf-8"))
        else:
            self.benchmark = None
        return self.is_loaded

    def predict_delay(
        self,
        *,
        distance_km: float,
        departure_hour: int,
        is_rush_hour: int,
        weather_code: int,
        courier_avg_speed_kmh: float,
        package_weight_kg: float,
    ) -> dict[str, Any]:
        """Predict delay probability, binary label, and risk tier for an order."""
        if self.bundle is None:
            raise RuntimeError("ML model artifact not loaded. Run backend/train_ml.py first.")

        feature_cols: list[str] = self.bundle["feature_cols"]
        model = self.bundle["model"]

        row = pd.DataFrame(
            [
                {
                    "distance_km": float(distance_km),
                    "departure_hour": int(departure_hour),
                    "is_rush_hour": int(is_rush_hour),
                    "weather_code": int(weather_code),
                    "courier_avg_speed_kmh": float(courier_avg_speed_kmh),
                    "package_weight_kg": float(package_weight_kg),
                }
            ],
            columns=feature_cols,
        )

        proba_delayed = float(model.predict_proba(row)[0][1])
        delay_pct = round(proba_delayed * 100.0, 2)
        predicted_delayed = bool(proba_delayed >= 0.5)

        if delay_pct >= 65.0:
            risk_level = "HIGH"
        elif delay_pct >= 35.0:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        top_features = []
        if self.benchmark and "feature_importance" in self.benchmark:
            labels = self.benchmark.get("feature_labels", {})
            for col, imp in list(self.benchmark["feature_importance"].items())[:4]:
                top_features.append(
                    {"feature": col, "label": labels.get(col, col), "importance_pct": imp}
                )

        return {
            "delay_probability": delay_pct,
            "predicted_delayed": predicted_delayed,
            "risk_level": risk_level,
            "model_name": self.bundle.get("model_name", "Random Forest"),
            "top_features": top_features,
        }

    def get_benchmark(self) -> dict[str, Any]:
        """Return saved model comparison metrics and feature importance."""
        if self.benchmark is None:
            if BENCHMARK_PATH.exists():
                self.benchmark = json.loads(BENCHMARK_PATH.read_text(encoding="utf-8"))
            else:
                raise RuntimeError("Benchmark JSON not found. Run backend/train_ml.py first.")
        return self.benchmark
