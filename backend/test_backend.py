"""Automated tests for Smart Proof-of-Delivery backend (isolated temp DB, MQTT disabled)."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

# Isolate test DB and disable external MQTT before importing app
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["SMART_POD_DB_PATH"] = str(Path(_TMP_DIR.name) / "test_smart_pod.db")
os.environ["DISABLE_MQTT"] = "1"

import pytest
from fastapi.testclient import TestClient

from backend.geofence import haversine_distance_m
from backend.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as tc:
        yield tc


def test_haversine_distances():
    assert haversine_distance_m(-6.2088, 106.8456, -6.2088, 106.8456) == 0.0
    d_345 = haversine_distance_m(-6.2088, 106.8456, -6.2057, 106.8456)
    assert 330.0 < d_345 < 360.0
    # ~44m north should be inside 50m geofence
    d_44 = haversine_distance_m(-6.2088, 106.8456, -6.2084, 106.8456)
    assert 40.0 < d_44 < 50.0


def test_health_and_seeded_defaults(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["orders_count"] == 3
    assert body["tokens_count"] == 3
    assert body["ml_loaded"] is True


def test_pwa_manifest_and_sw(client: TestClient):
    m = client.get("/manifest.json")
    assert m.status_code == 200
    assert m.json()["short_name"] == "Smart PoD"
    sw = client.get("/sw.js")
    assert sw.status_code == 200
    assert "smart-pod-v1" in sw.text


def test_dashboard_html_served(client: TestClient):
    res = client.get("/")
    assert res.status_code == 200
    assert "Smart Proof-of-Delivery" in res.text


def test_four_operational_scenarios(client: TestClient):
    orders = client.get("/api/orders").json()
    ord_ontime = next(o for o in orders if o["order_code"] == "ORD-2026-001")
    ord_delayed = next(o for o in orders if o["order_code"] == "ORD-2026-002")
    ord_geofence = next(o for o in orders if o["order_code"] == "ORD-2026-003")

    # Scenario 1: On-Time with registered Kartu Putih inside 50m
    s1 = client.post(
        "/api/events/simulate",
        json={
            "rfid_uid": "EB:9E:63:53",
            "latitude": -6.2088,
            "longitude": 106.8456,
            "order_id": ord_ontime["id"],
        },
    )
    assert s1.status_code == 201
    assert s1.json()["decision"] == "VERIFIED ON-TIME"
    assert s1.json()["distance_m"] == 0.0

    # Also verify registered 7-byte e-KTP UID (default public-safe SEED_EKTP_UID)
    ektp = client.post(
        "/api/events/simulate",
        json={
            "rfid_uid": "04:A1:B2:C3:D4:E5:00",
            "latitude": -6.2088,
            "longitude": 106.8456,
            "order_id": ord_ontime["id"],
        },
    )
    assert ektp.status_code == 201
    assert ektp.json()["decision"] == "VERIFIED ON-TIME"

    # Scenario 2: Legitimate Delayed (inside 50m, authorized UID, past deadline)
    s2 = client.post(
        "/api/events/simulate",
        json={
            "rfid_uid": "EB:9E:63:53",
            "latitude": -6.2088,
            "longitude": 106.8456,
            "order_id": ord_delayed["id"],
        },
    )
    assert s2.status_code == 201
    assert s2.json()["decision"] == "VERIFIED DELAYED"

    # Scenario 3: Geofence Alert (~345m away, authorized UID)
    s3 = client.post(
        "/api/events/simulate",
        json={
            "rfid_uid": "EB:9E:63:53",
            "latitude": -6.2088,
            "longitude": 106.8456,
            "order_id": ord_geofence["id"],
        },
    )
    assert s3.status_code == 201
    assert s3.json()["decision"] == "REJECTED (GEOFENCE ALERT)"
    assert s3.json()["distance_m"] > 300.0

    # Scenario 4: Auth Failed (inside 50m, unregistered Tag Biru)
    s4 = client.post(
        "/api/events/simulate",
        json={
            "rfid_uid": "1B:97:E4:CB",
            "latitude": -6.2088,
            "longitude": 106.8456,
            "order_id": ord_ontime["id"],
        },
    )
    assert s4.status_code == 201
    assert s4.json()["decision"] == "REJECTED (AUTH FAILED)"


def test_token_crud_and_order_activate(client: TestClient):
    res = client.post(
        "/api/tokens",
        json={
            "uid": "aa:bb:cc:dd",
            "label": "Test Card",
            "owner_name": "Tester",
            "is_authorized": True,
        },
    )
    assert res.status_code == 201
    assert res.json()["uid"] == "AA:BB:CC:DD"

    patch = client.patch("/api/tokens/AA:BB:CC:DD", json={"is_authorized": False})
    assert patch.status_code == 200
    assert patch.json()["is_authorized"] == 0

    deleted = client.delete("/api/tokens/AA:BB:CC:DD")
    assert deleted.status_code == 200

    orders = client.get("/api/orders").json()
    act = client.post(f"/api/orders/{orders[1]['id']}/activate")
    assert act.status_code == 200
    assert act.json()["is_active"] == 1


def test_ml_predict_and_benchmark(client: TestClient):
    bench = client.get("/api/ml/benchmark")
    assert bench.status_code == 200
    data = bench.json()
    assert "Random Forest" in data["model_comparison"]
    assert "Decision Tree" in data["model_comparison"]
    assert "Logistic Regression" in data["model_comparison"]

    pred = client.post(
        "/api/ml/predict",
        json={
            "distance_km": 15.0,
            "departure_hour": 17,
            "is_rush_hour": 1,
            "weather_code": 1,
            "courier_avg_speed_kmh": 14.0,
            "package_weight_kg": 4.5,
        },
    )
    assert pred.status_code == 200
    pbody = pred.json()
    assert 0.0 <= pbody["delay_probability"] <= 100.0
    assert pbody["risk_level"] in {"LOW", "MEDIUM", "HIGH"}


def test_photo_upload_and_csv_export(client: TestClient):
    events = client.get("/api/events").json()
    assert len(events) >= 1
    ev_id = events[0]["id"]

    # Minimal 1x1 PNG header bytes
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
        b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    up = client.post(
        f"/api/events/{ev_id}/photo",
        files={"file": ("proof.png", png_bytes, "image/png")},
    )
    assert up.status_code == 200
    assert up.json()["photo_url"].startswith("/uploads/")

    csv_res = client.get("/api/events/export/csv")
    assert csv_res.status_code == 200
    assert "rfid_uid" in csv_res.text
    assert "EB:9E:63:53" in csv_res.text
