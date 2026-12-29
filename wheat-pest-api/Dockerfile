# Multi-Stage Dockerfile: Exports best.pt -> best.onnx during build, runs ONLY ONNX Runtime (~150MB RAM)
FROM python:3.10-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y \
    libglib2.0-0 libsm6 libxext6 libxrender-dev libgl1 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir torch==2.4.1 torchvision==0.19.1 --extra-index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir "ultralytics>=8.3.0" onnx onnxslim "numpy<2.0.0"

COPY models/best.pt ./best.pt
ENV YOLO_CONFIG_DIR=/tmp/Ultralytics

RUN python -c "from ultralytics import YOLO; m = YOLO('best.pt'); m.export(format='onnx', imgsz=640, simplify=True)"

# --- Stage 2: Lightweight Production Runtime ---
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libglib2.0-0 libsm6 libxext6 libxrender-dev libgl1 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY --from=builder /build/best.onnx ./models/best.onnx

ENV MODEL_PATH=/app/models/best.onnx
ENV OMP_NUM_THREADS=1
ENV PORT=8000

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
