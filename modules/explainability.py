"""
OceanEye AI - Model Explainability Module

Provides human-readable explanations of actual YOLO predictions.
Does not claim to reveal the model's internal reasoning.
"""

MARINE_LIFE_CLASSES = {
    "eel", "starfish", "fish", "crab", "plant",
    "animal_misc", "shells", "bird", "shark",
    "jellyfish", "ray"
}


def get_class_group(class_name):

    name = str(class_name).strip().lower()

    if name == "trash":
        return "Marine trash"

    if name in MARINE_LIFE_CLASSES:
        return "Marine life or marine-related object"

    return "Other or unclassified object"


def get_confidence_interpretation(confidence_percent):

    confidence_percent = float(confidence_percent)

    if confidence_percent >= 70:
        category = "High"
        explanation = (
            "The model assigned a relatively high confidence score. "
            "Human verification is still necessary."
        )

    elif confidence_percent >= 30:
        category = "Medium"
        explanation = (
            "The prediction has moderate model confidence. "
            "Review the image region carefully."
        )

    else:
        category = "Low"
        explanation = (
            "The model assigned a low confidence score. "
            "This prediction is particularly uncertain."
        )

    return {
        "category": category,
        "interpretation": explanation
    }


def normalize_box(box):

    if box is None:
        return None

    try:
        if hasattr(box, "tolist"):
            box = box.tolist()

        if len(box) == 1 and isinstance(box[0], (list, tuple)):
            box = box[0]

        if len(box) != 4:
            return None

        return [float(value) for value in box]

    except (TypeError, ValueError, IndexError):
        return None


def explain_detection(detection, image_size=None):

    if not isinstance(detection, dict):
        raise TypeError("Detection must be a dictionary.")

    class_name = detection.get(
        "class_name",
        detection.get("class", "Unknown")
    )

    confidence = detection.get("confidence", 0)

    confidence_percent = detection.get(
        "confidence_percent",
        float(confidence) * 100
    )

    confidence_percent = round(float(confidence_percent), 2)

    confidence_info = get_confidence_interpretation(
        confidence_percent
    )

    box = normalize_box(
        detection.get("box", detection.get("bbox"))
    )

    width = None
    height = None
    area = None
    position = "Bounding-box coordinates unavailable."

    if box is not None:

        x1, y1, x2, y2 = box

        width = round(max(0, x2 - x1), 2)
        height = round(max(0, y2 - y1), 2)
        area = round(width * height, 2)

        position = (
            f"The predicted object is enclosed by a bounding box "
            f"from ({x1:.2f}, {y1:.2f}) to ({x2:.2f}, {y2:.2f})."
        )

        if image_size:
            image_width, image_height = image_size

            position += (
                f" The image dimensions are "
                f"{image_width} × {image_height} pixels."
            )

    class_group = get_class_group(class_name)

    if str(class_name).lower() == "trash":
        class_interpretation = (
            "The model classified this region as marine trash. "
            "This is a model prediction and should be checked visually."
        )
    elif str(class_name).lower() in MARINE_LIFE_CLASSES:
        class_interpretation = (
            f"The model classified this region as '{class_name}', "
            "a marine-life or marine-related category. "
            "It is not counted as a trash prediction."
        )
    else:
        class_interpretation = (
            f"The model returned the class '{class_name}'. "
            "Its identity should be verified by human review."
        )

    return {
        "detected_class": str(class_name),
        "class_group": class_group,
        "confidence": f"{confidence_percent}%",
        "confidence_percent": confidence_percent,
        "confidence_category": confidence_info["category"],
        "confidence_interpretation": confidence_info["interpretation"],
        "bounding_box": box,
        "box_width": width,
        "box_height": height,
        "box_area": area,
        "position_interpretation": position,
        "class_interpretation": class_interpretation,
        "limitation": (
            "Confidence is not verified accuracy. "
            "The explanation describes the model output, "
            "not its internal reasoning."
        )
    }


def explain_image_results(results):

    if not isinstance(results, dict):
        raise TypeError("Results must be a dictionary.")

    detections = results.get("detections", [])

    original_image = results.get("original_image")

    image_size = None

    if original_image is not None:
        try:
            image_size = original_image.size
        except Exception:
            image_size = None

    explanations = [
        explain_detection(item, image_size)
        for item in detections
    ]

    trash_count = sum(
        item["detected_class"].lower() == "trash"
        for item in explanations
    )

    other_count = len(explanations) - trash_count

    return {
        "total_detections": len(explanations),
        "trash_detections": trash_count,
        "other_detections": other_count,
        "detections": explanations,
        "summary": (
            f"The model returned {len(explanations)} prediction(s), "
            f"including {trash_count} trash prediction(s) "
            f"and {other_count} other prediction(s)."
        ),
        "limitation": (
            "These results describe model predictions only. "
            "They do not establish verified environmental pollution "
            "or reveal the model's internal reasoning. "
            "Human review is required."
        )
    }


print("OceanEye AI explainability module loaded.")
