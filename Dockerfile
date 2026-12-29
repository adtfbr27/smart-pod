FROM python:3.12-slim

RUN useradd -m -u 1000 user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    MQTT_BROKER=broker.hivemq.com \
    MQTT_PORT=8884 \
    MQTT_TRANSPORT=websockets \
    MQTT_WS_PATH=/mqtt \
    MQTT_USE_TLS=1 \
    SMART_POD_DB_PATH=/home/user/app/data/smart_pod.db

WORKDIR /home/user/app

COPY --chown=user:user requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY --chown=user:user logistics_delivery_dataset.csv ./
COPY --chown=user:user backend ./backend

RUN mkdir -p /home/user/app/data /home/user/app/backend/uploads \
    && chown -R user:user /home/user/app

USER user

RUN python -m backend.train_ml

EXPOSE 7860
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "7860"]
