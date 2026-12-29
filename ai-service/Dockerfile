# Multi-Stage Dockerfile: Converts .keras -> .onnx during build, runs ONLY ONNX Runtime (~150MB RAM)
FROM python:3.11-slim AS builder

WORKDIR /build
RUN pip install --no-cache-dir tensorflow-cpu tf2onnx onnx

COPY model/TerraLeaf_Model2_FINAL.keras ./TerraLeaf_Model2_FINAL.keras

RUN python -c "\
import numpy as np, tensorflow as tf, tf2onnx; \
m = tf.keras.models.load_model('TerraLeaf_Model2_FINAL.keras'); \
m.export('saved_model'); \
import subprocess; \
subprocess.check_call(['python', '-m', 'tf2onnx.convert', '--saved-model', 'saved_model', '--output', 'TerraLeaf_Model2_FINAL.onnx', '--opset', '15'])"

# --- Stage 2: Lightweight Production Runtime ---
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY model/TerraLeaf_Model2_classes.json ./model/TerraLeaf_Model2_classes.json
COPY model/TerraLeaf_Model2_FINAL_info.json ./model/TerraLeaf_Model2_FINAL_info.json
COPY --from=builder /build/TerraLeaf_Model2_FINAL.onnx ./model/TerraLeaf_Model2_FINAL.onnx

ENV PORT=8000
ENV HOST=0.0.0.0
ENV MODEL_PATH=model/TerraLeaf_Model2_FINAL.onnx
ENV CLASSES_JSON_PATH=model/TerraLeaf_Model2_classes.json
ENV ALLOWED_ORIGINS=*
ENV OMP_NUM_THREADS=1

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
