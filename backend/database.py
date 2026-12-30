"""Thread-safe SQLite database layer for Smart Proof-of-Delivery."""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from backend.config import (
    DB_PATH,
    DEFAULT_GEOFENCE_RADIUS_M,
    SEED_EKTP_UID,
    SEED_ORDERS_JSON,
    SEED_OWNER_NAME,
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class SmartPodDatabase:
    """Manages SQLite schema, seeding, and CRUD operations safely across threads."""

    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _init_schema(self) -> None:
        with self._lock:
            cur = self._conn.cursor()
            cur.executescript(
                """
                CREATE TABLE IF NOT EXISTS registered_tokens (
                    uid TEXT PRIMARY KEY,
                    label TEXT NOT NULL,
                    owner_name TEXT NOT NULL,
                    card_type TEXT NOT NULL DEFAULT 'ISO/IEC 14443-A',
                    is_authorized INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_code TEXT UNIQUE NOT NULL,
                    recipient_name TEXT NOT NULL,
                    address TEXT NOT NULL,
                    expected_uid TEXT,
                    target_lat REAL NOT NULL,
                    target_lon REAL NOT NULL,
                    geofence_radius_m REAL NOT NULL DEFAULT 50.0,
                    scheduled_deadline TEXT NOT NULL,
                    distance_km REAL NOT NULL,
                    departure_hour INTEGER NOT NULL,
                    is_rush_hour INTEGER NOT NULL,
                    weather_code INTEGER NOT NULL,
                    courier_avg_speed_kmh REAL NOT NULL,
                    package_weight_kg REAL NOT NULL,
                    ml_delay_prob REAL,
                    ml_risk_level TEXT,
                    status TEXT NOT NULL DEFAULT 'IN_TRANSIT',
                    is_active INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS delivery_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER,
                    order_code TEXT,
                    device_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    rfid_uid TEXT NOT NULL,
                    expected_uid TEXT,
                    token_label TEXT,
                    token_valid INTEGER NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    target_lat REAL NOT NULL,
                    target_lon REAL NOT NULL,
                    distance_m REAL NOT NULL,
                    geofence_radius_m REAL NOT NULL,
                    within_geofence INTEGER NOT NULL,
                    hdop REAL,
                    satellites INTEGER,
                    is_gps_lock INTEGER NOT NULL,
                    gps_mode TEXT NOT NULL,
                    device_timestamp TEXT,
                    received_at TEXT NOT NULL,
                    millis_uptime INTEGER,
                    decision TEXT NOT NULL,
                    alert_code TEXT NOT NULL,
                    photo_url TEXT,
                    raw_payload TEXT
                );
                """
            )
            # Safe idempotent migrations for existing SQLite databases
            order_cols = {
                row["name"] for row in cur.execute("PRAGMA table_info(orders)").fetchall()
            }
            if "expected_uid" not in order_cols:
                cur.execute("ALTER TABLE orders ADD COLUMN expected_uid TEXT")
            event_cols = {
                row["name"] for row in cur.execute("PRAGMA table_info(delivery_events)").fetchall()
            }
            if "expected_uid" not in event_cols:
                cur.execute("ALTER TABLE delivery_events ADD COLUMN expected_uid TEXT")
            self._conn.commit()

    def seed_defaults(self, ml_predictor: Callable[..., dict[str, Any]] | None = None) -> None:
        """Seed actual physical RFID tokens and 3 demo orders if tables are empty."""
        now = datetime.now(timezone.utc)
        now_iso = now.isoformat()

        with self._lock:
            token_count = self._conn.execute("SELECT COUNT(*) FROM registered_tokens").fetchone()[0]
            if token_count == 0:
                default_tokens = [
                    (
                        "EB:9E:63:53",
                        "Kartu Putih (Penerima Sah)",
                        SEED_OWNER_NAME,
                        "MIFARE Classic 1K (4-byte)",
                        1,
                        now_iso,
                    ),
                    (
                        SEED_EKTP_UID,
                        "e-KTP Penerima Sah",
                        SEED_OWNER_NAME if SEED_OWNER_NAME != "Budi Santoso" else "Penerima Utama (e-KTP)",
                        "ISO/IEC 14443-4 (7-byte)",
                        1,
                        now_iso,
                    ),
                    (
                        "1B:97:E4:CB",
                        "Tag Biru (Unregistered — Uji Skenario 4)",
                        "Unknown / Non-Recipient",
                        "MIFARE Classic 1K (4-byte)",
                        0,
                        now_iso,
                    ),
                ]
                self._conn.executemany(
                    """
                    INSERT INTO registered_tokens
                    (uid, label, owner_name, card_type, is_authorized, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    default_tokens,
                )

            order_count = self._conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            if order_count == 0:
                custom_orders: list[dict[str, Any]] | None = None
                if SEED_ORDERS_JSON:
                    try:
                        parsed = json.loads(SEED_ORDERS_JSON)
                        if isinstance(parsed, list) and len(parsed) > 0:
                            custom_orders = []
                            for idx, raw in enumerate(parsed):
                                if not isinstance(raw, dict):
                                    continue
                                offset_h = float(raw.get("deadline_offset_hours", 48))
                                custom_orders.append(
                                    {
                                        "order_code": str(raw["order_code"]).strip(),
                                        "recipient_name": str(raw["recipient_name"]).strip(),
                                        "address": str(raw["address"]).strip(),
                                        "expected_uid": (
                                            str(raw["expected_uid"]).strip().upper()
                                            if raw.get("expected_uid")
                                            else None
                                        ),
                                        "target_lat": float(raw["target_lat"]),
                                        "target_lon": float(raw["target_lon"]),
                                        "geofence_radius_m": float(
                                            raw.get("geofence_radius_m", DEFAULT_GEOFENCE_RADIUS_M)
                                        ),
                                        "scheduled_deadline": str(
                                            raw.get("scheduled_deadline")
                                            or (now + timedelta(hours=offset_h)).isoformat()
                                        ),
                                        "distance_km": float(raw.get("distance_km", 5.0)),
                                        "departure_hour": int(raw.get("departure_hour", 10)),
                                        "is_rush_hour": int(raw.get("is_rush_hour", 0)),
                                        "weather_code": int(raw.get("weather_code", 0)),
                                        "courier_avg_speed_kmh": float(
                                            raw.get("courier_avg_speed_kmh", 24.0)
                                        ),
                                        "package_weight_kg": float(
                                            raw.get("package_weight_kg", 1.5)
                                        ),
                                        "is_active": int(bool(raw.get("is_active", idx == 0))),
                                    }
                                )
                    except (ValueError, KeyError, TypeError):
                        custom_orders = None

                default_orders = custom_orders or [
                    {
                        "order_code": "ORD-2026-001",
                        "recipient_name": "Budi Santoso (Skenario 1: On-Time)",
                        "address": "Jl. Tebet Raya No. 12, Jakarta Selatan (Fallback Match)",
                        "expected_uid": "EB:9E:63:53",
                        "target_lat": -6.208800,
                        "target_lon": 106.845600,
                        "geofence_radius_m": DEFAULT_GEOFENCE_RADIUS_M,
                        "scheduled_deadline": (now + timedelta(hours=2)).isoformat(),
                        "distance_km": 6.5,
                        "departure_hour": 10,
                        "is_rush_hour": 0,
                        "weather_code": 0,
                        "courier_avg_speed_kmh": 26.0,
                        "package_weight_kg": 2.4,
                        "is_active": 1,
                    },
                    {
                        "order_code": "ORD-2026-002",
                        "recipient_name": "Siti Rahma (Skenario 2: Delayed)",
                        "address": "Jl. Tebet Barat Dalam No. 5, Jakarta Selatan (Deadline Lewat)",
                        "expected_uid": SEED_EKTP_UID,
                        "target_lat": -6.208800,
                        "target_lon": 106.845600,
                        "geofence_radius_m": DEFAULT_GEOFENCE_RADIUS_M,
                        "scheduled_deadline": (now - timedelta(minutes=45)).isoformat(),
                        "distance_km": 16.5,
                        "departure_hour": 17,
                        "is_rush_hour": 1,
                        "weather_code": 1,
                        "courier_avg_speed_kmh": 14.0,
                        "package_weight_kg": 5.2,
                        "is_active": 0,
                    },
                    {
                        "order_code": "ORD-2026-003",
                        "recipient_name": "Andi Pratama (Skenario 3: Geofence 345 m)",
                        "address": "Titik Uji 345 m Utara Fallback (Memicu Geofence Alert)",
                        "expected_uid": "EB:9E:63:53",
                        "target_lat": -6.205700,
                        "target_lon": 106.845600,
                        "geofence_radius_m": DEFAULT_GEOFENCE_RADIUS_M,
                        "scheduled_deadline": (now + timedelta(hours=2)).isoformat(),
                        "distance_km": 11.0,
                        "departure_hour": 14,
                        "is_rush_hour": 0,
                        "weather_code": 0,
                        "courier_avg_speed_kmh": 22.0,
                        "package_weight_kg": 3.1,
                        "is_active": 0,
                    },
                ]
                for item in default_orders:
                    ml_prob = None
                    ml_risk = None
                    if ml_predictor is not None:
                        pred = ml_predictor(
                            distance_km=item["distance_km"],
                            departure_hour=item["departure_hour"],
                            is_rush_hour=item["is_rush_hour"],
                            weather_code=item["weather_code"],
                            courier_avg_speed_kmh=item["courier_avg_speed_kmh"],
                            package_weight_kg=item["package_weight_kg"],
                        )
                        ml_prob = pred["delay_probability"]
                        ml_risk = pred["risk_level"]
                    self._conn.execute(
                        """
                        INSERT INTO orders (
                            order_code, recipient_name, address, expected_uid, target_lat, target_lon,
                            geofence_radius_m, scheduled_deadline, distance_km,
                            departure_hour, is_rush_hour, weather_code,
                            courier_avg_speed_kmh, package_weight_kg,
                            ml_delay_prob, ml_risk_level, status, is_active, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'IN_TRANSIT', ?, ?)
                        """,
                        (
                            item["order_code"],
                            item["recipient_name"],
                            item["address"],
                            item["expected_uid"],
                            item["target_lat"],
                            item["target_lon"],
                            item["geofence_radius_m"],
                            item["scheduled_deadline"],
                            item["distance_km"],
                            item["departure_hour"],
                            item["is_rush_hour"],
                            item["weather_code"],
                            item["courier_avg_speed_kmh"],
                            item["package_weight_kg"],
                            ml_prob,
                            ml_risk,
                            item["is_active"],
                            now_iso,
                        ),
                    )
            self._conn.commit()

    # ---------------------- Token CRUD ----------------------

    def list_tokens(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM registered_tokens ORDER BY is_authorized DESC, created_at ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def get_token(self, uid: str) -> dict[str, Any] | None:
        norm = uid.strip().upper()
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM registered_tokens WHERE UPPER(uid) = ?", (norm,)
            ).fetchone()
            return dict(row) if row else None

    def upsert_token(
        self,
        *,
        uid: str,
        label: str,
        owner_name: str,
        card_type: str = "ISO/IEC 14443-A",
        is_authorized: bool = True,
    ) -> dict[str, Any]:
        norm = uid.strip().upper()
        now_iso = utc_now_iso()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO registered_tokens (uid, label, owner_name, card_type, is_authorized, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(uid) DO UPDATE SET
                    label = excluded.label,
                    owner_name = excluded.owner_name,
                    card_type = excluded.card_type,
                    is_authorized = excluded.is_authorized
                """,
                (norm, label.strip(), owner_name.strip(), card_type.strip(), int(is_authorized), now_iso),
            )
            self._conn.commit()
            return dict(
                self._conn.execute("SELECT * FROM registered_tokens WHERE uid = ?", (norm,)).fetchone()
            )

    def update_token(
        self,
        uid: str,
        *,
        is_authorized: bool | None = None,
        label: str | None = None,
        owner_name: str | None = None,
    ) -> dict[str, Any] | None:
        norm = uid.strip().upper()
        with self._lock:
            existing = self._conn.execute(
                "SELECT * FROM registered_tokens WHERE UPPER(uid) = ?", (norm,)
            ).fetchone()
            if not existing:
                return None
            new_auth = int(is_authorized) if is_authorized is not None else existing["is_authorized"]
            new_label = label.strip() if label is not None else existing["label"]
            new_owner = owner_name.strip() if owner_name is not None else existing["owner_name"]
            self._conn.execute(
                """
                UPDATE registered_tokens
                SET is_authorized = ?, label = ?, owner_name = ?
                WHERE uid = ?
                """,
                (new_auth, new_label, new_owner, existing["uid"]),
            )
            self._conn.commit()
            return dict(
                self._conn.execute(
                    "SELECT * FROM registered_tokens WHERE uid = ?", (existing["uid"],)
                ).fetchone()
            )

    def delete_token(self, uid: str) -> bool:
        norm = uid.strip().upper()
        with self._lock:
            cur = self._conn.execute(
                "DELETE FROM registered_tokens WHERE UPPER(uid) = ?", (norm,)
            )
            self._conn.commit()
            return cur.rowcount > 0

    # ---------------------- Order CRUD ----------------------

    def list_orders(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM orders ORDER BY id ASC").fetchall()
            return [dict(r) for r in rows]

    def get_order(self, order_id: int) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            return dict(row) if row else None

    def get_order_by_code(self, order_code: str) -> dict[str, Any] | None:
        norm = order_code.strip().upper()
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM orders WHERE UPPER(order_code) = ?", (norm,)
            ).fetchone()
            return dict(row) if row else None

    def get_active_order(self) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM orders WHERE is_active = 1 ORDER BY id ASC LIMIT 1"
            ).fetchone()
            if not row:
                row = self._conn.execute("SELECT * FROM orders ORDER BY id ASC LIMIT 1").fetchone()
            return dict(row) if row else None

    def create_order(self, data: dict[str, Any]) -> dict[str, Any]:
        now_iso = utc_now_iso()
        raw_owner = data.get("expected_uid")
        expected_uid = str(raw_owner).strip().upper() if raw_owner and str(raw_owner).strip() else None
        with self._lock:
            if data.get("is_active"):
                self._conn.execute("UPDATE orders SET is_active = 0")
            cur = self._conn.execute(
                """
                INSERT INTO orders (
                    order_code, recipient_name, address, expected_uid, target_lat, target_lon,
                    geofence_radius_m, scheduled_deadline, distance_km,
                    departure_hour, is_rush_hour, weather_code,
                    courier_avg_speed_kmh, package_weight_kg,
                    ml_delay_prob, ml_risk_level, status, is_active, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'IN_TRANSIT', ?, ?)
                """,
                (
                    data["order_code"],
                    data["recipient_name"],
                    data["address"],
                    expected_uid,
                    data["target_lat"],
                    data["target_lon"],
                    data.get("geofence_radius_m", DEFAULT_GEOFENCE_RADIUS_M),
                    data["scheduled_deadline"],
                    data["distance_km"],
                    data["departure_hour"],
                    int(data["is_rush_hour"]),
                    int(data["weather_code"]),
                    data["courier_avg_speed_kmh"],
                    data["package_weight_kg"],
                    data.get("ml_delay_prob"),
                    data.get("ml_risk_level"),
                    int(bool(data.get("is_active", False))),
                    now_iso,
                ),
            )
            self._conn.commit()
            return dict(
                self._conn.execute("SELECT * FROM orders WHERE id = ?", (cur.lastrowid,)).fetchone()
            )

    def update_order_owner(self, order_id: int, expected_uid: str | None) -> dict[str, Any] | None:
        norm = str(expected_uid).strip().upper() if expected_uid and str(expected_uid).strip() else None
        with self._lock:
            existing = self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            if not existing:
                return None
            self._conn.execute(
                "UPDATE orders SET expected_uid = ? WHERE id = ?", (norm, order_id)
            )
            self._conn.commit()
            return dict(self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())

    def delete_order(self, order_id: int) -> bool:
        with self._lock:
            cur = self._conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            if cur.rowcount > 0:
                active_row = self._conn.execute(
                    "SELECT id FROM orders WHERE is_active = 1 LIMIT 1"
                ).fetchone()
                if not active_row:
                    first_row = self._conn.execute(
                        "SELECT id FROM orders ORDER BY id ASC LIMIT 1"
                    ).fetchone()
                    if first_row:
                        self._conn.execute(
                            "UPDATE orders SET is_active = 1 WHERE id = ?", (first_row["id"],)
                        )
            self._conn.commit()
            return cur.rowcount > 0

    def activate_order(self, order_id: int) -> dict[str, Any] | None:
        with self._lock:
            existing = self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            if not existing:
                return None
            self._conn.execute("UPDATE orders SET is_active = 0")
            self._conn.execute("UPDATE orders SET is_active = 1 WHERE id = ?", (order_id,))
            self._conn.commit()
            return dict(self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())

    def update_order_target(
        self,
        order_id: int,
        *,
        target_lat: float,
        target_lon: float,
        geofence_radius_m: float | None = None,
    ) -> dict[str, Any] | None:
        with self._lock:
            existing = self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            if not existing:
                return None
            radius = geofence_radius_m if geofence_radius_m is not None else existing["geofence_radius_m"]
            self._conn.execute(
                """
                UPDATE orders
                SET target_lat = ?, target_lon = ?, geofence_radius_m = ?
                WHERE id = ?
                """,
                (target_lat, target_lon, radius, order_id),
            )
            self._conn.commit()
            return dict(self._conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())

    # ---------------------- Events CRUD ----------------------

    def insert_event(self, event: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO delivery_events (
                    order_id, order_code, device_id, event_type, rfid_uid, expected_uid, token_label,
                    token_valid, latitude, longitude, target_lat, target_lon,
                    distance_m, geofence_radius_m, within_geofence, hdop, satellites,
                    is_gps_lock, gps_mode, device_timestamp, received_at, millis_uptime,
                    decision, alert_code, photo_url, raw_payload
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.get("order_id"),
                    event.get("order_code"),
                    event["device_id"],
                    event["event_type"],
                    event["rfid_uid"],
                    event.get("expected_uid"),
                    event.get("token_label"),
                    int(bool(event["token_valid"])),
                    event["latitude"],
                    event["longitude"],
                    event["target_lat"],
                    event["target_lon"],
                    event["distance_m"],
                    event["geofence_radius_m"],
                    int(bool(event["within_geofence"])),
                    event.get("hdop"),
                    event.get("satellites"),
                    int(bool(event["is_gps_lock"])),
                    event["gps_mode"],
                    event.get("device_timestamp"),
                    event["received_at"],
                    event.get("millis_uptime"),
                    event["decision"],
                    event["alert_code"],
                    event.get("photo_url"),
                    event.get("raw_payload"),
                ),
            )
            if event.get("order_id") is not None and str(event["decision"]).startswith("VERIFIED"):
                self._conn.execute(
                    "UPDATE orders SET status = ? WHERE id = ?",
                    (event["decision"], event["order_id"]),
                )
            self._conn.commit()
            return dict(
                self._conn.execute(
                    "SELECT * FROM delivery_events WHERE id = ?", (cur.lastrowid,)
                ).fetchone()
            )

    def list_events(self, limit: int = 200) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM delivery_events ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_event(self, event_id: int) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM delivery_events WHERE id = ?", (event_id,)
            ).fetchone()
            return dict(row) if row else None

    def set_event_photo(self, event_id: int, photo_url: str) -> dict[str, Any] | None:
        with self._lock:
            existing = self._conn.execute(
                "SELECT * FROM delivery_events WHERE id = ?", (event_id,)
            ).fetchone()
            if not existing:
                return None
            self._conn.execute(
                "UPDATE delivery_events SET photo_url = ? WHERE id = ?", (photo_url, event_id)
            )
            self._conn.commit()
            return dict(
                self._conn.execute(
                    "SELECT * FROM delivery_events WHERE id = ?", (event_id,)
                ).fetchone()
            )

    def clear_events(self) -> int:
        with self._lock:
            cur = self._conn.execute("DELETE FROM delivery_events")
            self._conn.execute("UPDATE orders SET status = 'IN_TRANSIT'")
            self._conn.commit()
            return cur.rowcount

    def counts(self) -> dict[str, int]:
        with self._lock:
            return {
                "orders_count": self._conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
                "tokens_count": self._conn.execute("SELECT COUNT(*) FROM registered_tokens").fetchone()[0],
                "events_count": self._conn.execute("SELECT COUNT(*) FROM delivery_events").fetchone()[0],
            }
