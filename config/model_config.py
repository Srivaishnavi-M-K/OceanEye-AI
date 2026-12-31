
"""
OceanEye AI - Model Configuration

This file contains developer-controlled settings
for the marine trash detection model.
"""

# ==========================================
# MODEL INFORMATION
# ==========================================

MODEL_NAME = "FathomNet Trash Detector"

MODEL_VERSION = "1.0"

MODEL_ARCHITECTURE = "YOLOv8x"

# ==========================================
# HUGGING FACE CONFIGURATION
# ==========================================

MODEL_SOURCE = "huggingface"

HF_REPOSITORY = "FathomNet/trash-detector"

HF_FILENAME = (
    "trash_mbari_09072023_640imgsz_50epochs_yolov8.pt"
)

HF_REVISION = None

# ==========================================
# LOCAL MODEL CONFIGURATION
# ==========================================

LOCAL_MODEL_PATH = "models/custom_model.pt"

# ==========================================
# DETECTION CONFIGURATION
# ==========================================

DEFAULT_CONFIDENCE = 0.10

MIN_CONFIDENCE = 0.01

MAX_CONFIDENCE = 0.90

CONFIDENCE_STEP = 0.01

MAX_DETECTIONS = 300

# ==========================================
# MODEL CLASS CONFIGURATION
# ==========================================

PRIMARY_TRASH_CLASS = "trash"

# ==========================================
# DEVICE CONFIGURATION
# ==========================================

# Automatically select GPU when available.
# Otherwise, use CPU.

DEVICE = "auto"

# ==========================================
# MODEL ATTRIBUTION
# ==========================================

MODEL_DEVELOPER = "MBARI Researchers"

MODEL_SOURCE_ORGANIZATION = "FathomNet"

MODEL_LICENSE = "CC BY 4.0"

print("OceanEye AI model configuration loaded.")
