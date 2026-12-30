"""Configuration constants for the Smart Proof-of-Delivery backend."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent.parent
BACKEND_DIR: Path = Path(__file__).resolve().parent

DB_PATH: Path = Path(os.getenv("SMART_POD_DB_PATH", str(BACKEND_DIR / "smart_pod.db")))
UPLOAD_DIR: Path = Path(os.getenv("SMART_POD_UPLOAD_DIR", str(BACKEND_DIR / "uploads")))
STATIC_DIR: Path = BACKEND_DIR / "static"

DATASET_PATH: Path = BASE_DIR / "logistics_delivery_dataset.csv"
MODEL_PATH: Path = BACKEND_DIR / "rf_model.joblib"
BENCHMARK_PATH: Path = BACKEND_DIR / "ml_benchmark_actual.json"

MQTT_BROKER: str = os.getenv("MQTT_BROKER", "broker.hivemq.com")
MQTT_PORT: int = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TRANSPORT: str = os.getenv("MQTT_TRANSPORT", "tcp").strip().lower()
MQTT_WS_PATH: str = os.getenv("MQTT_WS_PATH", "/mqtt").strip()
MQTT_USE_TLS: bool = os.getenv("MQTT_USE_TLS", "0") == "1"
MQTT_TOPIC_TELEMETRY: str = "iot/pod/telemetry"
MQTT_TOPIC_STATUS: str = "iot/pod/status"
DISABLE_MQTT: bool = os.getenv("DISABLE_MQTT", "0") == "1"
SEED_EKTP_UID: str = os.getenv("SEED_EKTP_UID", "04:A1:B2:C3:D4:E5:00").strip().upper()
SEED_OWNER_NAME: str = os.getenv("SEED_OWNER_NAME", "Budi Santoso").strip() or "Budi Santoso"
SEED_ORDERS_JSON: str = os.getenv("SEED_ORDERS_JSON", "").strip()

DEFAULT_GEOFENCE_RADIUS_M: float = 50.0
DELAY_GRACE_MINUTES: int = 5
MAX_UPLOAD_BYTES: int = 5 * 1024 * 1024
ALLOWED_IMAGE_EXTENSIONS: frozenset[str] = frozenset({".jpg", ".jpeg", ".png", ".webp"})
