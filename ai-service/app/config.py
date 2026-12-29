# Updated for TerraLeaf Model 2 (ONNX Runtime) & Render/HF Spaces
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", 8000))
    model_path: str = os.getenv("MODEL_PATH", "model/TerraLeaf_Model2_FINAL.onnx")
    classes_path: str = os.getenv("CLASSES_JSON_PATH", "model/TerraLeaf_Model2_classes.json")
    allowed_origins: str = os.getenv("ALLOWED_ORIGINS", "*")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

FALLBACK_CLASSES = [
    "BrownRust",
    "Healthy",
    "Mildew",
    "Septoria",
    "YellowRust"
]
