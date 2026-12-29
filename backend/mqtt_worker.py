"""Background MQTT subscriber using paho-mqtt v2 (CallbackAPIVersion.VERSION2)."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Callable

import paho.mqtt.client as mqtt

from backend.config import (
    MQTT_BROKER,
    MQTT_PORT,
    MQTT_TOPIC_STATUS,
    MQTT_TOPIC_TELEMETRY,
    MQTT_TRANSPORT,
    MQTT_USE_TLS,
    MQTT_WS_PATH,
)

logger = logging.getLogger("smart_pod.mqtt")


class MqttWorker:
    """Subscribes to telemetry and status topics on the MQTT broker."""

    def __init__(
        self,
        *,
        on_telemetry: Callable[[dict[str, Any], str], None],
        on_status: Callable[[dict[str, Any]], None],
        broker: str = MQTT_BROKER,
        port: int = MQTT_PORT,
        transport: str = MQTT_TRANSPORT,
        ws_path: str = MQTT_WS_PATH,
        use_tls: bool = MQTT_USE_TLS,
    ) -> None:
        self.broker = broker
        self.port = port
        self.transport = transport
        self.ws_path = ws_path
        self.use_tls = use_tls
        self._on_telemetry = on_telemetry
        self._on_status = on_status

        self.connected: bool = False
        self.last_message_at: str | None = None
        self.last_error: str | None = None
        self.device_status: dict[str, Any] = {
            "device": "ESP8266-POD-NODE-01",
            "status": "UNKNOWN",
            "updated_at": None,
        }

        client_id = f"smart-pod-backend-{uuid.uuid4().hex[:8]}"
        self._client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=client_id,
            transport=self.transport,
            protocol=mqtt.MQTTv311,
        )
        if self.transport == "websockets":
            self._client.ws_set_options(path=self.ws_path)
        if self.use_tls:
            self._client.tls_set()
        self._client.reconnect_delay_set(min_delay=2, max_delay=15)
        self._client.on_connect = self._handle_connect
        self._client.on_disconnect = self._handle_disconnect
        self._client.on_message = self._handle_message
        self._started = False

    def start(self) -> None:
        if self._started:
            return
        self._started = True
        try:
            self._client.connect_async(self.broker, self.port, keepalive=60)
            self._client.loop_start()
            logger.info("MQTT worker started for %s:%d", self.broker, self.port)
        except Exception as exc:  # pragma: no cover - network edge
            self.last_error = str(exc)
            logger.warning("Failed to start MQTT worker: %s", exc)

    def stop(self) -> None:
        if not self._started:
            return
        self._started = False
        try:
            self._client.disconnect()
            self._client.loop_stop()
        except Exception as exc:  # pragma: no cover - shutdown edge
            logger.warning("Error stopping MQTT worker: %s", exc)
        self.connected = False

    def _handle_connect(
        self,
        client: mqtt.Client,
        userdata: Any,
        flags: mqtt.ConnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: mqtt.Properties | None,
    ) -> None:
        if reason_code == 0:
            self.connected = True
            self.last_error = None
            client.subscribe(MQTT_TOPIC_TELEMETRY, qos=0)
            client.subscribe(MQTT_TOPIC_STATUS, qos=0)
            logger.info(
                "MQTT connected to %s:%d, subscribed to %s & %s",
                self.broker,
                self.port,
                MQTT_TOPIC_TELEMETRY,
                MQTT_TOPIC_STATUS,
            )
        else:
            self.connected = False
            self.last_error = f"Connect refused: {reason_code}"
            logger.warning("MQTT connect refused: %s", reason_code)

    def _handle_disconnect(
        self,
        client: mqtt.Client,
        userdata: Any,
        disconnect_flags: mqtt.DisconnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: mqtt.Properties | None,
    ) -> None:
        self.connected = False
        logger.warning("MQTT disconnected (reason=%s)", reason_code)

    def _handle_message(
        self,
        client: mqtt.Client,
        userdata: Any,
        msg: mqtt.MQTTMessage,
    ) -> None:
        raw_text = msg.payload.decode("utf-8", errors="replace").strip()
        now_iso = datetime.now(timezone.utc).isoformat()

        if msg.topic == MQTT_TOPIC_STATUS:
            try:
                data = json.loads(raw_text)
            except json.JSONDecodeError:
                data = {"device": "ESP8266-POD-NODE-01", "status": raw_text}
            data["updated_at"] = now_iso
            self.device_status = data
            self.last_message_at = now_iso
            try:
                self._on_status(data)
            except Exception as exc:
                logger.exception("Error handling MQTT status callback: %s", exc)
            return

        if msg.topic == MQTT_TOPIC_TELEMETRY:
            # Ignore stale retained telemetry on reconnect/startup
            if msg.retain:
                logger.info("Ignoring retained MQTT telemetry message.")
                return
            try:
                payload = json.loads(raw_text)
            except json.JSONDecodeError:
                logger.warning("Malformed MQTT telemetry JSON ignored: %s", raw_text)
                return
            self.last_message_at = now_iso
            self.device_status = {
                "device": payload.get("device_id", "ESP8266-POD-NODE-01"),
                "status": "ONLINE",
                "updated_at": now_iso,
            }
            try:
                self._on_telemetry(payload, raw_text)
            except Exception as exc:
                logger.exception("Error handling MQTT telemetry callback: %s", exc)
