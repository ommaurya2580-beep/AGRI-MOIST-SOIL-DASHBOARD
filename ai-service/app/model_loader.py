# Lightweight ONNX Runtime Model Loader (No TensorFlow in production!)
import os
import json
import logging
import onnxruntime as ort
from app.config import settings, FALLBACK_CLASSES

logger = logging.getLogger(__name__)


class ModelManager:
    def __init__(self):
        self.model = None
        self.input_name = None
        self.classes = []

    def load_model(self):
        logger.info(f"Loading ONNX model from {settings.model_path}...")
        if not os.path.exists(settings.model_path):
            raise FileNotFoundError(f"Model file not found at {settings.model_path}")

        try:
            sess_options = ort.SessionOptions()
            sess_options.intra_op_num_threads = 1
            sess_options.inter_op_num_threads = 1
            self.model = ort.InferenceSession(
                settings.model_path,
                sess_options=sess_options,
                providers=["CPUExecutionProvider"],
            )
            self.input_name = self.model.get_inputs()[0].name
            logger.info(f"ONNX model loaded successfully (input: {self.input_name}).")
        except Exception as e:
            logger.error(f"Failed to load ONNX model: {e}")
            raise

    def load_classes(self):
        logger.info(f"Loading classes from {settings.classes_path}...")
        if os.path.exists(settings.classes_path):
            try:
                with open(settings.classes_path, 'r') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.classes = data
                    elif isinstance(data, dict):
                        if "classes" in data and isinstance(data["classes"], list):
                            self.classes = data["classes"]
                        elif all(k.isdigit() for k in data.keys()):
                            sorted_keys = sorted(data.keys(), key=int)
                            self.classes = [data[k] for k in sorted_keys]
                        else:
                            sorted_items = sorted(data.items(), key=lambda item: item[1])
                            self.classes = [item[0] for item in sorted_items]
                    logger.info(f"Classes loaded from JSON: {self.classes}")
            except Exception as e:
                logger.warning(f"Failed to parse classes JSON ({e}). Using fallback.")
                self.classes = FALLBACK_CLASSES
        else:
            logger.warning("Classes JSON not found. Using fallback class order.")
            self.classes = FALLBACK_CLASSES

    def initialize(self):
        self.load_classes()
        self.load_model()


model_manager = ModelManager()
