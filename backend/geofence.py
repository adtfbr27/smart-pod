"""Haversine geofence calculation and handover decision logic."""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any

from backend.config import DEFAULT_GEOFENCE_RADIUS_M, DELAY_GRACE_MINUTES

EARTH_RADIUS_M: float = 6_371_000.0


def haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return great-circle distance in meters between two WGS-84 coordinates."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    a = min(1.0, max(0.0, a))
    c = 2.0 * math.asin(math.sqrt(a))
    return EARTH_RADIUS_M * c


def parse_utc_iso(ts: str) -> datetime:
    """Parse an ISO-8601 timestamp string into a timezone-aware UTC datetime."""
    cleaned = ts.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def evaluate_handover(
    *,
    lat: float,
    lon: float,
    target_lat: float,
    target_lon: float,
    token_valid: bool,
    scheduled_deadline_iso: str,
    arrival_dt_utc: datetime | None = None,
    geofence_radius_m: float = DEFAULT_GEOFENCE_RADIUS_M,
    grace_minutes: int = DELAY_GRACE_MINUTES,
    recipient_match: bool = True,
) -> dict[str, Any]:
    """Evaluate spatial geofence, token authorization, owner binding, and punctuality."""
    distance_m = round(haversine_distance_m(lat, lon, target_lat, target_lon), 2)
    within_geofence = distance_m <= geofence_radius_m

    arrival = arrival_dt_utc or datetime.now(timezone.utc)
    if arrival.tzinfo is None:
        arrival = arrival.replace(tzinfo=timezone.utc)
    deadline = parse_utc_iso(scheduled_deadline_iso)
    is_delayed = arrival > (deadline + timedelta(minutes=grace_minutes))

    if not token_valid and not within_geofence:
        decision = "REJECTED (GEOFENCE + AUTH FAILED)"
        alert_code = "ALERT_DUAL_FAILURE"
    elif token_valid and not recipient_match and not within_geofence:
        decision = "REJECTED (GEOFENCE + WRONG RECIPIENT)"
        alert_code = "ALERT_DUAL_MISMATCH"
    elif not token_valid:
        decision = "REJECTED (AUTH FAILED)"
        alert_code = "ALERT_UNAUTHORIZED_TOKEN"
    elif not recipient_match:
        decision = "REJECTED (WRONG RECIPIENT)"
        alert_code = "ALERT_WRONG_RECIPIENT"
    elif not within_geofence:
        decision = "REJECTED (GEOFENCE ALERT)"
        alert_code = "ALERT_GEOFENCE_MISMATCH"
    elif is_delayed:
        decision = "VERIFIED DELAYED"
        alert_code = "OK_DELAYED"
    else:
        decision = "VERIFIED ON-TIME"
        alert_code = "OK_ON_TIME"

    return {
        "distance_m": distance_m,
        "within_geofence": within_geofence,
        "recipient_match": recipient_match,
        "is_delayed": is_delayed,
        "decision": decision,
        "alert_code": alert_code,
    }
