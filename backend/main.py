"""FastAPI application for Smart Proof-of-Delivery (Phase 4)."""

from __future__ import annotations

import asyncio
import csv
import io
import json
import logging
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.config import (
    ALLOWED_IMAGE_EXTENSIONS,
    DB_PATH,
    DEFAULT_GEOFENCE_RADIUS_M,
    DISABLE_MQTT,
    MAX_UPLOAD_BYTES,
    MQTT_BROKER,
    MQTT_PORT,
    STATIC_DIR,
    UPLOAD_DIR,
)
from backend.database import SmartPodDatabase, utc_now_iso
from backend.geofence import evaluate_handover
from backend.ml_service import MLDelayService
from backend.mqtt_worker import MqttWorker

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("smart_pod.api")


# ---------------------- Pydantic Schemas ----------------------


class TokenCreate(BaseModel):
    uid: str = Field(..., min_length=4, max_length=64)
    label: str = Field(..., min_length=1, max_length=120)
    owner_name: str = Field(..., min_length=1, max_length=120)
    card_type: str = Field(default="ISO/IEC 14443-A", max_length=80)
    is_authorized: bool = True


class TokenUpdate(BaseModel):
    is_authorized: bool | None = None
    label: str | None = Field(default=None, max_length=120)
    owner_name: str | None = Field(default=None, max_length=120)


class OrderCreate(BaseModel):
    order_code: str = Field(..., min_length=2, max_length=64)
    recipient_name: str = Field(..., min_length=1, max_length=120)
    address: str = Field(..., min_length=1, max_length=240)
    expected_uid: str | None = Field(default=None, max_length=64)
    target_lat: float = Field(..., ge=-90.0, le=90.0)
    target_lon: float = Field(..., ge=-180.0, le=180.0)
    geofence_radius_m: float = Field(default=DEFAULT_GEOFENCE_RADIUS_M, gt=0.0, le=5000.0)
    scheduled_deadline: str
    distance_km: float = Field(..., gt=0.0, le=500.0)
    departure_hour: int = Field(..., ge=0, le=23)
    is_rush_hour: int = Field(..., ge=0, le=1)
    weather_code: int = Field(..., ge=0, le=3)
    courier_avg_speed_kmh: float = Field(..., gt=0.0, le=120.0)
    package_weight_kg: float = Field(..., gt=0.0, le=100.0)
    is_active: bool = True


class OrderOwnerUpdate(BaseModel):
    expected_uid: str | None = Field(default=None, max_length=64)


class ScanQrRequest(BaseModel):
    qr_payload: str = Field(..., min_length=2, max_length=512)
    lock_lat: float | None = Field(default=None, ge=-90.0, le=90.0)
    lock_lon: float | None = Field(default=None, ge=-180.0, le=180.0)


class OrderTargetUpdate(BaseModel):
    target_lat: float = Field(..., ge=-90.0, le=90.0)
    target_lon: float = Field(..., ge=-180.0, le=180.0)
    geofence_radius_m: float | None = Field(default=None, gt=0.0, le=5000.0)


class SimulateTapRequest(BaseModel):
    rfid_uid: str = Field(default="EB:9E:63:53", min_length=4, max_length=64)
    latitude: float = Field(default=-6.208800, ge=-90.0, le=90.0)
    longitude: float = Field(default=106.845600, ge=-180.0, le=180.0)
    hdop: float = Field(default=1.15, ge=0.0, le=99.9)
    satellites: int = Field(default=7, ge=0, le=50)
    is_gps_lock: bool = True
    device_id: str = Field(default="SIMULATOR-NODE-01", max_length=64)
    order_id: int | None = None


class MLPredictRequest(BaseModel):
    distance_km: float = Field(..., gt=0.0, le=500.0)
    departure_hour: int = Field(..., ge=0, le=23)
    is_rush_hour: int = Field(..., ge=0, le=1)
    weather_code: int = Field(..., ge=0, le=3)
    courier_avg_speed_kmh: float = Field(..., gt=0.0, le=120.0)
    package_weight_kg: float = Field(..., gt=0.0, le=100.0)


# ---------------------- WebSocket Manager ----------------------


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self._connections.add(ws)

    def disconnect(self, ws: WebSocket) -> None:
        self._connections.discard(ws)

    async def broadcast(self, message: dict[str, Any]) -> None:
        stale: list[WebSocket] = []
        for ws in list(self._connections):
            try:
                await ws.send_json(message)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self._connections.discard(ws)

    @property
    def count(self) -> int:
        return len(self._connections)


# ---------------------- App State & Helpers ----------------------

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
STATIC_DIR.mkdir(parents=True, exist_ok=True)

db = SmartPodDatabase(DB_PATH)
ml_service = MLDelayService()
ws_manager = ConnectionManager()
event_loop: asyncio.AbstractEventLoop | None = None


def _extract_order_code(qr_payload: str) -> str:
    """Parse order code from SMARTPOD:<CODE>, JSON, URL, or raw string."""
    raw = qr_payload.strip()
    if raw.startswith("{"):
        try:
            obj = json.loads(raw)
            code = obj.get("order_code") or obj.get("code")
            if code:
                return str(code).strip().upper()
        except json.JSONDecodeError:
            pass
    if raw.upper().startswith("SMARTPOD:"):
        rest = raw[9:].strip()
        for sep in ("|", "?", " "):
            if sep in rest:
                rest = rest.split(sep, 1)[0]
        return rest.strip().upper()
    if "/order/" in raw.lower():
        idx = raw.lower().rfind("/order/")
        rest = raw[idx + 7 :].strip().strip("/")
        return rest.split("?", 1)[0].split("/", 1)[0].upper()
    return raw.upper()


def _schedule_broadcast(message: dict[str, Any]) -> None:
    if event_loop is not None and event_loop.is_running():
        asyncio.run_coroutine_threadsafe(ws_manager.broadcast(message), event_loop)


def process_telemetry_payload(
    payload: dict[str, Any],
    raw_payload: str,
    *,
    order_id_override: int | None = None,
) -> dict[str, Any]:
    """Validate, persist, and evaluate a handover telemetry JSON payload."""
    order = db.get_order(order_id_override) if order_id_override else db.get_active_order()
    if order is None:
        raise ValueError("No active delivery order available for verification.")

    rfid_uid = str(payload.get("rfid_uid", "")).strip().upper()
    if not rfid_uid:
        raise ValueError("Missing rfid_uid in telemetry payload.")

    loc = payload.get("location") or {}
    lat = float(loc.get("latitude", 0.0))
    lon = float(loc.get("longitude", 0.0))
    hdop = float(loc.get("hdop", 99.9))
    satellites = int(loc.get("satellites", 0))
    is_gps_lock = bool(loc.get("is_gps_lock", False))
    gps_mode = "LIVE_GPS_FIX" if is_gps_lock else "NO_FIX_FALLBACK"

    token = db.get_token(rfid_uid)
    token_valid = bool(token and token.get("is_authorized", 0) == 1)
    token_label = token["label"] if token else "Unregistered Token"

    expected_uid = str(order.get("expected_uid") or "").strip().upper() or None
    recipient_match = True if not expected_uid else (rfid_uid == expected_uid)

    arrival_dt = datetime.now(timezone.utc)
    result = evaluate_handover(
        lat=lat,
        lon=lon,
        target_lat=float(order["target_lat"]),
        target_lon=float(order["target_lon"]),
        token_valid=token_valid,
        scheduled_deadline_iso=str(order["scheduled_deadline"]),
        arrival_dt_utc=arrival_dt,
        geofence_radius_m=float(order["geofence_radius_m"]),
        recipient_match=recipient_match,
    )

    event_record = db.insert_event(
        {
            "order_id": order["id"],
            "order_code": order["order_code"],
            "device_id": str(payload.get("device_id", "ESP8266-POD-NODE-01")),
            "event_type": str(payload.get("event_type", "PROOF_OF_DELIVERY_TAP")),
            "rfid_uid": rfid_uid,
            "expected_uid": expected_uid,
            "token_label": token_label,
            "token_valid": token_valid,
            "latitude": lat,
            "longitude": lon,
            "target_lat": float(order["target_lat"]),
            "target_lon": float(order["target_lon"]),
            "distance_m": result["distance_m"],
            "geofence_radius_m": float(order["geofence_radius_m"]),
            "within_geofence": result["within_geofence"],
            "hdop": round(hdop, 2),
            "satellites": satellites,
            "is_gps_lock": is_gps_lock,
            "gps_mode": gps_mode,
            "device_timestamp": str(payload.get("timestamp", "")),
            "received_at": arrival_dt.isoformat(),
            "millis_uptime": int(payload["millis_uptime"]) if payload.get("millis_uptime") is not None else None,
            "decision": result["decision"],
            "alert_code": result["alert_code"],
            "photo_url": None,
            "raw_payload": raw_payload,
        }
    )

    _schedule_broadcast({"type": "event_recorded", "data": event_record})
    return event_record


def _on_mqtt_telemetry(payload: dict[str, Any], raw_text: str) -> None:
    record = process_telemetry_payload(payload, raw_text)
    logger.info(
        "MQTT PoD event #%s | UID=%s | d=%.2fm | %s",
        record["id"],
        record["rfid_uid"],
        record["distance_m"],
        record["decision"],
    )


def _on_mqtt_status(status_payload: dict[str, Any]) -> None:
    _schedule_broadcast({"type": "device_status", "data": status_payload})


mqtt_worker = MqttWorker(
    on_telemetry=_on_mqtt_telemetry,
    on_status=_on_mqtt_status,
    broker=MQTT_BROKER,
    port=MQTT_PORT,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global event_loop
    event_loop = asyncio.get_running_loop()

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    ml_service.load()
    db.seed_defaults(ml_predictor=ml_service.predict_delay if ml_service.is_loaded else None)

    if not DISABLE_MQTT:
        mqtt_worker.start()
    else:
        logger.info("MQTT disabled via DISABLE_MQTT=1")

    yield

    if not DISABLE_MQTT:
        mqtt_worker.stop()
    event_loop = None


app = FastAPI(
    title="Smart Proof-of-Delivery API",
    description="Two-Factor IoT Handover Verification (ESP8266 + RFID RC522 + GPS Neo-6M) & Random Forest Delay Prediction",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def add_cache_control_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path in {"/", "/sw.js", "/manifest.json"} or path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, must-revalidate"
    return response

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


# ---------------------- Frontend ----------------------


@app.get("/", include_in_schema=False)
async def serve_dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/manifest.json", include_in_schema=False)
async def serve_manifest() -> FileResponse:
    return FileResponse(STATIC_DIR / "manifest.json", media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
async def serve_service_worker() -> FileResponse:
    return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript")


# ---------------------- Health ----------------------


@app.get("/api/health")
async def get_health() -> dict[str, Any]:
    counts = db.counts()
    return {
        "status": "ok",
        "server_time": utc_now_iso(),
        "ml_loaded": ml_service.is_loaded,
        "mqtt_disabled": DISABLE_MQTT,
        "mqtt_connected": mqtt_worker.connected,
        "mqtt_transport": mqtt_worker.transport,
        "mqtt_broker": f"{MQTT_BROKER}:{MQTT_PORT}",
        "mqtt_last_message_at": mqtt_worker.last_message_at,
        "mqtt_last_error": mqtt_worker.last_error,
        "device_status": mqtt_worker.device_status,
        "ws_clients": ws_manager.count,
        **counts,
    }


# ---------------------- Orders ----------------------


@app.get("/api/orders")
async def list_orders() -> list[dict[str, Any]]:
    return db.list_orders()


@app.post("/api/orders", status_code=201)
async def create_order(body: OrderCreate) -> dict[str, Any]:
    data = body.model_dump()
    if ml_service.is_loaded:
        pred = ml_service.predict_delay(
            distance_km=body.distance_km,
            departure_hour=body.departure_hour,
            is_rush_hour=body.is_rush_hour,
            weather_code=body.weather_code,
            courier_avg_speed_kmh=body.courier_avg_speed_kmh,
            package_weight_kg=body.package_weight_kg,
        )
        data["ml_delay_prob"] = pred["delay_probability"]
        data["ml_risk_level"] = pred["risk_level"]

    try:
        created = db.create_order(data)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to create order: {exc}") from exc

    await ws_manager.broadcast({"type": "order_changed", "data": db.list_orders()})
    return created


@app.post("/api/orders/scan-qr")
async def scan_order_qr(body: ScanQrRequest) -> dict[str, Any]:
    order_code = _extract_order_code(body.qr_payload)
    order = db.get_order_by_code(order_code)
    if not order:
        raise HTTPException(
            status_code=404,
            detail=f"Order '{order_code}' tidak ditemukan di sistem.",
        )

    active_order = db.activate_order(order["id"])
    geofence_locked = False
    if body.lock_lat is not None and body.lock_lon is not None:
        updated = db.update_order_target(
            order["id"],
            target_lat=body.lock_lat,
            target_lon=body.lock_lon,
        )
        if updated:
            active_order = updated
            geofence_locked = True

    expected_uid = str((active_order or {}).get("expected_uid") or "").strip().upper()
    expected_token = db.get_token(expected_uid) if expected_uid else None

    await ws_manager.broadcast({"type": "order_changed", "data": db.list_orders()})
    await ws_manager.broadcast(
        {
            "type": "qr_scanned",
            "data": {
                "order_code": active_order["order_code"] if active_order else order_code,
                "expected_uid": expected_uid or None,
                "geofence_locked_to_courier": geofence_locked,
            },
        }
    )
    return {
        "order": active_order,
        "expected_token": expected_token,
        "geofence_locked_to_courier": geofence_locked,
    }


@app.post("/api/orders/{order_id}/activate")
async def activate_order(order_id: int) -> dict[str, Any]:
    activated = db.activate_order(order_id)
    if not activated:
        raise HTTPException(status_code=404, detail="Order not found")
    await ws_manager.broadcast({"type": "order_changed", "data": db.list_orders()})
    return activated


@app.patch("/api/orders/{order_id}/owner")
async def update_order_owner(order_id: int, body: OrderOwnerUpdate) -> dict[str, Any]:
    updated = db.update_order_owner(order_id, body.expected_uid)
    if not updated:
        raise HTTPException(status_code=404, detail="Order not found")
    await ws_manager.broadcast({"type": "order_changed", "data": db.list_orders()})
    return updated


@app.patch("/api/orders/{order_id}/target")
async def update_order_target(order_id: int, body: OrderTargetUpdate) -> dict[str, Any]:
    updated = db.update_order_target(
        order_id,
        target_lat=body.target_lat,
        target_lon=body.target_lon,
        geofence_radius_m=body.geofence_radius_m,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Order not found")
    await ws_manager.broadcast({"type": "order_changed", "data": db.list_orders()})
    return updated


@app.delete("/api/orders/{order_id}")
async def remove_order(order_id: int) -> dict[str, Any]:
    deleted = db.delete_order(order_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Order not found")
    await ws_manager.broadcast({"type": "order_changed", "data": db.list_orders()})
    return {"deleted": True, "order_id": order_id}


# ---------------------- Tokens ----------------------


@app.get("/api/tokens")
async def list_tokens() -> list[dict[str, Any]]:
    return db.list_tokens()


@app.post("/api/tokens", status_code=201)
async def create_or_update_token(body: TokenCreate) -> dict[str, Any]:
    token = db.upsert_token(
        uid=body.uid,
        label=body.label,
        owner_name=body.owner_name,
        card_type=body.card_type,
        is_authorized=body.is_authorized,
    )
    await ws_manager.broadcast({"type": "tokens_changed", "data": db.list_tokens()})
    return token


@app.patch("/api/tokens/{uid}")
async def patch_token(uid: str, body: TokenUpdate) -> dict[str, Any]:
    updated = db.update_token(
        uid,
        is_authorized=body.is_authorized,
        label=body.label,
        owner_name=body.owner_name,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Token UID not found")
    await ws_manager.broadcast({"type": "tokens_changed", "data": db.list_tokens()})
    return updated


@app.delete("/api/tokens/{uid}")
async def remove_token(uid: str) -> dict[str, Any]:
    deleted = db.delete_token(uid)
    if not deleted:
        raise HTTPException(status_code=404, detail="Token UID not found")
    await ws_manager.broadcast({"type": "tokens_changed", "data": db.list_tokens()})
    return {"deleted": True, "uid": uid.upper()}


# ---------------------- Events ----------------------


@app.get("/api/events")
async def list_events(limit: int = 200) -> list[dict[str, Any]]:
    return db.list_events(limit=max(1, min(limit, 1000)))


@app.post("/api/events/simulate", status_code=201)
async def simulate_handover_event(body: SimulateTapRequest) -> dict[str, Any]:
    payload = {
        "device_id": body.device_id,
        "event_type": "SIMULATED_POD_TAP",
        "rfid_uid": body.rfid_uid.upper(),
        "timestamp": utc_now_iso(),
        "millis_uptime": 0,
        "location": {
            "latitude": body.latitude,
            "longitude": body.longitude,
            "hdop": body.hdop,
            "satellites": body.satellites,
            "is_gps_lock": body.is_gps_lock,
        },
    }
    try:
        return process_telemetry_payload(
            payload,
            json.dumps(payload),
            order_id_override=body.order_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/events/{event_id}/photo")
async def upload_event_photo(event_id: int, file: UploadFile = File(...)) -> dict[str, Any]:
    event = db.get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}",
        )

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File too large (max 5 MB).")

    filename = f"pod_{event_id}_{uuid.uuid4().hex[:8]}{ext}"
    dest_path = UPLOAD_DIR / filename
    dest_path.write_bytes(content)

    photo_url = f"/uploads/{filename}"
    updated = db.set_event_photo(event_id, photo_url)
    await ws_manager.broadcast({"type": "photo_uploaded", "data": updated})
    return updated


@app.get("/api/events/export/csv")
async def export_events_csv() -> StreamingResponse:
    events = db.list_events(limit=5000)
    buffer = io.StringIO()
    fieldnames = [
        "id",
        "received_at",
        "order_code",
        "device_id",
        "event_type",
        "rfid_uid",
        "expected_uid",
        "token_label",
        "token_valid",
        "latitude",
        "longitude",
        "target_lat",
        "target_lon",
        "distance_m",
        "geofence_radius_m",
        "within_geofence",
        "hdop",
        "satellites",
        "is_gps_lock",
        "gps_mode",
        "decision",
        "alert_code",
        "photo_url",
    ]
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    for ev in events:
        writer.writerow({k: ev.get(k) for k in fieldnames})
    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="smart_pod_events.csv"'},
    )


@app.delete("/api/events")
async def clear_all_events() -> dict[str, Any]:
    deleted_count = db.clear_events()
    await ws_manager.broadcast({"type": "events_cleared", "data": {"deleted": deleted_count}})
    return {"deleted": deleted_count}


# ---------------------- ML ----------------------


@app.post("/api/ml/predict")
async def predict_delay_endpoint(body: MLPredictRequest) -> dict[str, Any]:
    if not ml_service.is_loaded:
        raise HTTPException(status_code=503, detail="ML model is not loaded.")
    return ml_service.predict_delay(**body.model_dump())


@app.get("/api/ml/benchmark")
async def get_ml_benchmark() -> dict[str, Any]:
    try:
        return ml_service.get_benchmark()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


# ---------------------- WebSocket ----------------------


@app.websocket("/ws/live")
async def websocket_live(ws: WebSocket) -> None:
    await ws_manager.connect(ws)
    try:
        await ws.send_json(
            {
                "type": "snapshot",
                "data": {
                    "mqtt_connected": mqtt_worker.connected,
                    "device_status": mqtt_worker.device_status,
                },
            }
        )
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)
    except Exception:
        ws_manager.disconnect(ws)
