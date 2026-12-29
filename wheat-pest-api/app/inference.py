# Lightweight ONNX Runtime YOLO11s Inference (No PyTorch/Ultralytics in production!)
import os
import logging
import cv2
import numpy as np
import onnxruntime as ort

logger = logging.getLogger(__name__)

MODEL_PATH = os.environ.get("MODEL_PATH", "models/best.onnx")
INPUT_SIZE = 640
IOU_THRESHOLD = 0.45

CLASS_NAMES = {
    0: "english_grain_aphid",
    1: "green_bug",
    2: "bird_cherry_oat_aphid",
    3: "wheat_blossom_midge",
    4: "penthaleus_major",
    5: "longlegged_spider_mite",
    6: "wheat_phloeothrips",
    7: "wheat_sawfly",
    8: "cerodonta_denticornis",
}

session = None
input_name = None

try:
    if os.path.exists(MODEL_PATH):
        sess_options = ort.SessionOptions()
        sess_options.intra_op_num_threads = 1
        sess_options.inter_op_num_threads = 1
        session = ort.InferenceSession(
            MODEL_PATH,
            sess_options=sess_options,
            providers=["CPUExecutionProvider"],
        )
        input_name = session.get_inputs()[0].name
        logger.info(f"YOLO11s ONNX model loaded from {MODEL_PATH} (input: {input_name})")
    else:
        logger.warning(f"ONNX model not found at {MODEL_PATH}")
except Exception as e:
    logger.error(f"Failed to load ONNX model at {MODEL_PATH}: {e}")
    session = None


def _letterbox(img: np.ndarray, new_shape: int = INPUT_SIZE):
    """Resize and pad image while keeping aspect ratio (YOLO standard)."""
    h, w = img.shape[:2]
    ratio = min(new_shape / h, new_shape / w)
    new_unpad = (int(round(w * ratio)), int(round(h * ratio)))
    dw = (new_shape - new_unpad[0]) / 2.0
    dh = (new_shape - new_unpad[1]) / 2.0

    if (w, h) != new_unpad:
        img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_LINEAR)

    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    padded = cv2.copyMakeBorder(
        img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(114, 114, 114)
    )
    return padded, ratio, dw, dh


def get_predictions(img: np.ndarray, conf_threshold: float = 0.15):
    """Run YOLO11s ONNX inference and return NMS-filtered bounding boxes."""
    if session is None or img is None:
        return []

    orig_h, orig_w = img.shape[:2]
    padded, ratio, dw, dh = _letterbox(img, INPUT_SIZE)

    # BGR -> RGB, HWC -> CHW, normalize [0, 1]
    blob = cv2.cvtColor(padded, cv2.COLOR_BGR2RGB).transpose(2, 0, 1)
    blob = np.ascontiguousarray(blob, dtype=np.float32) / 255.0
    blob = np.expand_dims(blob, axis=0)

    outputs = session.run(None, {input_name: blob})[0]  # (1, 4 + num_classes, 8400)
    preds = np.squeeze(outputs, axis=0).T  # (8400, 4 + num_classes)

    boxes_cxcywh = preds[:, :4]
    class_scores = preds[:, 4:]

    class_ids = np.argmax(class_scores, axis=1)
    confidences = class_scores[np.arange(len(class_scores)), class_ids]

    mask = confidences >= conf_threshold
    if not np.any(mask):
        return []

    boxes_cxcywh = boxes_cxcywh[mask]
    confidences = confidences[mask]
    class_ids = class_ids[mask]

    # Convert (cx, cy, w, h) in 640x640 padded space -> original image (x1, y1, w, h) for NMS
    cx, cy, bw, bh = boxes_cxcywh[:, 0], boxes_cxcywh[:, 1], boxes_cxcywh[:, 2], boxes_cxcywh[:, 3]
    x1 = np.clip((cx - bw / 2.0 - dw) / ratio, 0, orig_w)
    y1 = np.clip((cy - bh / 2.0 - dh) / ratio, 0, orig_h)
    x2 = np.clip((cx + bw / 2.0 - dw) / ratio, 0, orig_w)
    y2 = np.clip((cy + bh / 2.0 - dh) / ratio, 0, orig_h)

    nms_boxes = np.stack([x1, y1, x2 - x1, y2 - y1], axis=1).tolist()
    indices = cv2.dnn.NMSBoxes(nms_boxes, confidences.tolist(), conf_threshold, IOU_THRESHOLD)

    detections = []
    if len(indices) > 0:
        for idx in np.array(indices).flatten():
            cls_id = int(class_ids[idx])
            detections.append({
                "class_id": cls_id,
                "class_name": CLASS_NAMES.get(cls_id, "unknown"),
                "confidence": float(confidences[idx]),
                "bbox": {
                    "x1": int(round(x1[idx])),
                    "y1": int(round(y1[idx])),
                    "x2": int(round(x2[idx])),
                    "y2": int(round(y2[idx])),
                }
            })

    return detections
