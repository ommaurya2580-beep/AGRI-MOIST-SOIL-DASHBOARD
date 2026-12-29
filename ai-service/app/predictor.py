# Lightweight ONNX Runtime Inference Pipeline
import io
import logging
import numpy as np
from PIL import Image, UnidentifiedImageError
from app.model_loader import model_manager

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit


async def process_image_and_predict(file_bytes: bytes):
    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("File exceeds maximum allowed size of 10MB.")

    try:
        image = Image.open(io.BytesIO(file_bytes))
        if image.mode != "RGB":
            image = image.convert("RGB")
    except UnidentifiedImageError:
        raise ValueError("Invalid or corrupted image file.")
    except Exception as e:
        logger.error(f"Image processing error: {str(e)}")
        raise ValueError("Failed to process the uploaded image.")

    image = image.resize((224, 224))
    img_array = np.array(image, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)  # (1, 224, 224, 3)

    # Note: Keras EfficientNet-B0 includes an internal Rescaling layer, preserved in ONNX.
    try:
        outputs = model_manager.model.run(None, {model_manager.input_name: img_array})
        probs = outputs[0][0]
    except Exception as e:
        logger.error(f"Inference error: {str(e)}")
        raise RuntimeError("Model inference failed.")

    classes = model_manager.classes
    if len(probs) != len(classes):
        raise RuntimeError("Model output dimension does not match number of loaded classes.")

    probabilities_dict = {
        cls_name: round(float(probs[i]) * 100, 2)
        for i, cls_name in enumerate(classes)
    }

    top_index = int(np.argmax(probs))
    top_class = classes[top_index]
    top_confidence = probabilities_dict[top_class]

    return {
        "success": True,
        "prediction": top_class,
        "confidence": top_confidence,
        "probabilities": probabilities_dict
    }
