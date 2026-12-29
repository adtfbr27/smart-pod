# Smart Proof-of-Delivery (Smart PoD)

Two-Factor IoT Handover Verification System combining **ESP8266 WeMos D1 R1**, **RFID-RC522** (13.56 MHz / ISO 14443-A including 7-byte e-KTP), **u-blox Neo-6M GPS**, **MQTT (`broker.hivemq.com:1883`)**, **FastAPI + Haversine 50 m Geofence**, **Random Forest Delay Prediction**, and an installable **Mobile PWA GIS Dashboard**.

## Architecture

```text
RFID Card / e-KTP + GPS Neo-6M
        │
        ▼
ESP8266 WeMos D1 R1 (CH340G)
        │  MQTT (iot/pod/telemetry & iot/pod/status)
        ▼
HiveMQ Public Broker (broker.hivemq.com:1883)
        │  paho-mqtt v2 subscriber
        ▼
FastAPI Backend + Haversine 50 m + SQLite + Random Forest ML
        │  REST + WebSocket (/ws/live)
        ▼
Light-Mode GIS Web Dashboard / Installable Mobile PWA
```

## Firmware Setup (WeMos D1 R1)

1. Copy `firmware/Smart_Proof_of_Delivery_NodeMCU/secrets.example.h` to `secrets.h`.
2. Fill in your 2.4 GHz Wi-Fi SSID & password (do not commit `secrets.h`).
3. Install board `esp8266:esp8266` and libraries: `MFRC522`, `TinyGPSPlus`, `PubSubClient`, `ArduinoJson@6.21.5`.
4. Select board **`LOLIN(WeMos) D1 R1`** and upload.

See [`Smart_Proof_of_Delivery_Hardware_Wiring_and_Firmware_Guide.md`](Smart_Proof_of_Delivery_Hardware_Wiring_and_Firmware_Guide.md) for the exact WeMos D1 R1 pin mapping.

## Run Locally

```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.train_ml
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000` (API docs at `http://localhost:8000/docs`).

## Deploy Free on Render.com (Blueprint)

1. Push this repo to GitHub.
2. In Render.com, choose **New → Blueprint** and select this repository (`render.yaml` is pre-configured for `region: singapore`, `plan: free`).
3. Optionally set `SEED_EKTP_UID` in Render Environment Variables to pre-authorize your 7-byte e-KTP UID.
4. Once deployed (`https://<app>.onrender.com`), open it on Chrome mobile and tap **Install App / Add to Home Screen** to install the **Smart PoD** mobile app with direct rear-camera parcel photo capture.

> Note: On Render's Free tier, instances sleep after 15 minutes of inactivity (~30–40 s wake-up) and local SQLite/uploads reset on restart or redeploy.

## Tests

```powershell
.\.venv\Scripts\pytest.exe backend\test_backend.py -v
```
