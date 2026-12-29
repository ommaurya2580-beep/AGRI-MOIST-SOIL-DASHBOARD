# Multi-Stage Dockerfile: Converts .keras -> .onnx during build, runs ONLY ONNX Runtime (~150MB RAM)
FROM python:3.11-slim AS builder

WORKDIR /build
RUN pip install --no-cache-dir tensorflow-cpu tf2onnx onnx

COPY model/TerraLeaf_Model2_FINAL.keras ./TerraLeaf_Model2_FINAL.keras

RUN python -c "\
import subprocess, tensorflow as tf; \
m = tf.keras.models.load_model('TerraLeaf_Model2_FINAL.keras'); \
inp = tf.keras.Input(shape=(224, 224, 3), name='image_input'); \
x = m.layers[2](inp, training=False); \
x = m.layers[3](x); \
x = m.layers[4](x, training=False); \
out = m.layers[5](x); \
inf_model = tf.keras.Model(inp, out); \
inf_model.export('saved_model'); \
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
