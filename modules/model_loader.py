
"""
OceanEye AI - Model Loader

Downloads, loads and validates the marine trash
detection model.
"""

import os
import torch

from pathlib import Path
from ultralytics import YOLO
from huggingface_hub import hf_hub_download

from config import model_config as config


def get_device():

    if config.DEVICE == "auto":
        return 0 if torch.cuda.is_available() else "cpu"

    if config.DEVICE == "cpu":
        return "cpu"

    return config.DEVICE


def download_model():

    if config.MODEL_SOURCE == "huggingface":

        print("Downloading FathomNet model...")

        model_path = hf_hub_download(
            repo_id=config.HF_REPOSITORY,
            filename=config.HF_FILENAME,
            revision=config.HF_REVISION
        )

        return model_path

    elif config.MODEL_SOURCE == "local":

        model_path = Path(config.LOCAL_MODEL_PATH)

        if not model_path.exists():
            raise FileNotFoundError(
                f"Local model not found: {model_path}"
            )

        return str(model_path)

    else:

        raise ValueError(
            "Unsupported MODEL_SOURCE. "
            "Use 'huggingface' or 'local'."
        )


def load_model():

    print("Loading OceanEye AI model...")

    model_path = download_model()

    model = YOLO(model_path)

    # Validate model classes.
    class_names = model.names

    if isinstance(class_names, dict):
        available_classes = list(class_names.values())
    else:
        available_classes = list(class_names)

    normalized_classes = [
        str(name).strip().lower()
        for name in available_classes
    ]

    if config.PRIMARY_TRASH_CLASS.lower() not in normalized_classes:

        raise ValueError(
            "Model validation failed: "
            "Expected trash category was not found. "
            f"Available classes: {available_classes}"
        )

    device = get_device()

    print("Model loaded successfully!")
    print("Model:", config.MODEL_NAME)
    print("Version:", config.MODEL_VERSION)
    print("Device:", device)
    print("Available classes:", available_classes)

    return model, device


if __name__ == "__main__":

    model, device = load_model()

    print("\nOceanEye AI model loader test completed.")
