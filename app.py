"""Hugging Face Spaces (Gradio / ZeroGPU SDK) entrypoint for Smart Proof-of-Delivery."""

from __future__ import annotations

import os
from pathlib import Path

# Disable Gradio 5/6 SSR Node proxy (otherwise HF Spaces binds port 7860 before Uvicorn)
os.environ["GRADIO_SSR_MODE"] = "False"

# Cloud defaults for Hugging Face Spaces (set before importing backend.config/main)
os.environ.setdefault("MQTT_BROKER", "broker.hivemq.com")
os.environ.setdefault("MQTT_PORT", "8884")
os.environ.setdefault("MQTT_TRANSPORT", "websockets")
os.environ.setdefault("MQTT_WS_PATH", "/mqtt")
os.environ.setdefault("MQTT_USE_TLS", "1")
os.environ.setdefault("SMART_POD_DB_PATH", "/tmp/smart_pod.db")
os.environ.setdefault("SMART_POD_UPLOAD_DIR", "/tmp/smart_pod_uploads")

import gradio as gr
import uvicorn

try:
    import spaces
except ImportError:  # Local development without Hugging Face ZeroGPU package
    class _LocalSpaces:
        @staticmethod
        def GPU(fn=None, **_kwargs):
            if fn is not None:
                return fn
            return lambda inner: inner

    spaces = _LocalSpaces()

from backend.config import MODEL_PATH
from backend.train_ml import train_and_evaluate

# Ensure trained Random Forest model exists on fresh container boot
if not Path(MODEL_PATH).exists():
    train_and_evaluate()

from backend.main import app as fastapi_app
from backend.main import ml_service

if not ml_service.is_loaded:
    ml_service.load()


@spaces.GPU
def predict_delay_gpu(
    distance_km: float,
    departure_hour: int,
    is_rush_hour: int,
    weather_code: int,
    courier_avg_speed_kmh: float,
    package_weight_kg: float,
) -> str:
    """Module-level @spaces.GPU handler for ZeroGPU compatibility."""
    result = ml_service.predict_delay(
        distance_km=float(distance_km),
        departure_hour=int(departure_hour),
        is_rush_hour=int(is_rush_hour),
        weather_code=int(weather_code),
        courier_avg_speed_kmh=float(courier_avg_speed_kmh),
        package_weight_kg=float(package_weight_kg),
    )
    return (
        f"Delay Probability: {result['delay_probability']:.1f}% | "
        f"Risk Level: {result['risk_level']} | Model: {result['model_name']}"
    )


with gr.Blocks(title="Smart Proof-of-Delivery") as demo:
    gr.Markdown(
        "## Smart Proof-of-Delivery (Smart PoD)\n"
        "The full interactive GIS & Mobile PWA dashboard is served at the root URL (`/`).\n\n"
        "- [Open Smart PoD GIS Dashboard](/)\n"
        "- [Open FastAPI Swagger Docs](/docs)\n"
        "- [Health Check JSON](/api/health)"
    )
    with gr.Row():
        d_km = gr.Number(value=12.5, label="Distance (km)")
        d_hr = gr.Number(value=17, label="Departure Hour (0-23)", precision=0)
        d_rush = gr.Number(value=1, label="Rush Hour (0/1)", precision=0)
    with gr.Row():
        d_wx = gr.Number(value=1, label="Weather (0=Clear, 1=Rainy)", precision=0)
        d_spd = gr.Number(value=18.0, label="Courier Avg Speed (km/h)")
        d_wt = gr.Number(value=4.2, label="Package Weight (kg)")
    run_btn = gr.Button("Predict Delay Risk")
    out_box = gr.Textbox(label="Prediction Result")
    run_btn.click(
        fn=predict_delay_gpu,
        inputs=[d_km, d_hr, d_rush, d_wx, d_spd, d_wt],
        outputs=out_box,
    )

try:
    app = gr.mount_gradio_app(fastapi_app, demo, path="/gradio", ssr_mode=False)
except TypeError:
    app = gr.mount_gradio_app(fastapi_app, demo, path="/gradio")


if __name__ == "__main__":
    port = int(os.getenv("PORT", os.getenv("GRADIO_SERVER_PORT", "7860")))
    print(
        f"[smart-pod] Starting Uvicorn on 0.0.0.0:{port} "
        f"(GRADIO_SSR_MODE={os.getenv('GRADIO_SSR_MODE')})",
        flush=True,
    )
    uvicorn.run(app, host="0.0.0.0", port=port)
