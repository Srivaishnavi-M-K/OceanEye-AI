
"""
OceanEye AI - Image Detection Module
Performs marine trash detection and confidence classification.
"""

import numpy as np
from PIL import Image
from collections import Counter

from config import model_config as config
from modules.confidence import classify_confidence


def assess_pollution(trash_count):
    if trash_count == 0:
        return "No trash detected"
    elif trash_count <= 2:
        return "Low"
    elif trash_count <= 5:
        return "Moderate"
    else:
        return "High"


def detect_image(model, image, confidence=None):

    # Load PyTorch only when image detection is requested.
    import torch

    if confidence is None:
        confidence = config.DEFAULT_CONFIDENCE

    if not 0.01 <= confidence <= 0.90:
        raise ValueError("Confidence must be between 0.01 and 0.90.")

    if not isinstance(image, Image.Image):
        raise TypeError("Input must be a PIL Image.")

    image = image.convert("RGB")
    image_array = np.array(image)

    results = model.predict(
        source=image_array,
        conf=confidence,
        max_det=config.MAX_DETECTIONS,
        device=0 if torch.cuda.is_available() else "cpu",
        verbose=False
    )

    result = results[0]

    detections = []
    class_counts = Counter()

    if result.boxes is not None:

        for box in result.boxes:

            class_id = int(box.cls[0].item())
            class_name = result.names[class_id]
            score = float(box.conf[0].item())

            coordinates = [
                round(float(value), 2)
                for value in box.xyxy[0].tolist()
            ]

            confidence_info = classify_confidence(score)

            detection = {
                "class_id": class_id,
                "class_name": class_name,
                "confidence": score,
                "confidence_percent": confidence_info["percentage"],
                "confidence_category": confidence_info["category"],
                "confidence_color": confidence_info["color"],
                "box": coordinates
            }

            detections.append(detection)
            class_counts[class_name] += 1

    trash_detections = [
        detection for detection in detections
        if detection["class_name"].lower()
        == config.PRIMARY_TRASH_CLASS.lower()
    ]

    other_detections = [
        detection for detection in detections
        if detection["class_name"].lower()
        != config.PRIMARY_TRASH_CLASS.lower()
    ]

    annotated_array = result.plot(
        conf=True,
        labels=True,
        boxes=True
    )

    annotated_image = Image.fromarray(
        annotated_array[..., ::-1]
    )

    trash_count = len(trash_detections)

    screening = assess_pollution(trash_count)

    return {
        "original_image": image,
        "annotated_image": annotated_image,
        "detections": detections,
        "trash_detections": trash_detections,
        "other_detections": other_detections,
        "total_detections": len(detections),
        "trash_count": trash_count,
        "other_count": len(other_detections),
        "class_counts": dict(class_counts),
        "pollution_screening": screening,
        "confidence_threshold": confidence
    }


print("OceanEye AI image detection module loaded.")
