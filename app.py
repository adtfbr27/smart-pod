"""Hugging Face Spaces (Gradio SDK) entrypoint for Smart Proof-of-Delivery."""

from __future__ import annotations

import os
from pathlib import Path

# Cloud defaults for Hugging Face Spaces (set before importing backend.config/main)
os.environ.setdefault("MQTT_BROKER", "broker.hivemq.com")
os.environ.setdefault("MQTT_PORT", "8884")
os.environ.setdefault("MQTT_TRANSPORT", "websockets")
os.environ.setdefault("MQTT_WS_PATH", "/mqtt")
os.environ.setdefault("MQTT_USE_TLS", "1")
os.environ.setdefault("SMART_POD_DB_PATH", "/tmp/smart_pod.db")
os.environ.setdefault("SMART_POD_UPLOAD_DIR", "/tmp/smart_pod_uploads")

import uvicorn

from backend.config import MODEL_PATH
from backend.train_ml import train_and_evaluate

# Ensure trained Random Forest model exists on fresh container boot
if not Path(MODEL_PATH).exists():
    train_and_evaluate()

from backend.main import app as fastapi_app

# Mount a lightweight Gradio companion page at /gradio to satisfy HF Gradio SDK cleanly
try:
    import gradio as gr

    with gr.Blocks(title="Smart Proof-of-Delivery") as demo:
        gr.Markdown(
            "## Smart Proof-of-Delivery (Smart PoD)\n"
            "The full interactive GIS & Mobile PWA dashboard is served at the root URL (`/`).\n\n"
            "- [Open Smart PoD GIS Dashboard](/)\n"
            "- [Open FastAPI Swagger Docs](/docs)\n"
            "- [Health Check JSON](/api/health)"
        )

    app = gr.mount_gradio_app(fastapi_app, demo, path="/gradio")
except Exception:
    app = fastapi_app


if __name__ == "__main__":
    port = int(os.getenv("PORT", os.getenv("GRADIO_SERVER_PORT", "7860")))
    uvicorn.run(app, host="0.0.0.0", port=port)
