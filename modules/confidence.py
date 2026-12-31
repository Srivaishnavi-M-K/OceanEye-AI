
"""
OceanEye AI - Confidence Classification

Classifies model predictions into confidence categories.
"""

def classify_confidence(confidence):
    """
    Accepts confidence as a decimal between 0 and 1.
    Example: 0.65 means 65%.
    """

    if not isinstance(confidence, (int, float)):
        raise TypeError("Confidence must be a number.")

    if not 0 <= confidence <= 1:
        raise ValueError("Confidence must be between 0 and 1.")

    percentage = confidence * 100

    if percentage >= 70:
        category = "High"
        color = "green"

    elif percentage >= 30:
        category = "Medium"
        color = "orange"

    else:
        category = "Low"
        color = "red"

    return {
        "category": category,
        "color": color,
        "percentage": round(percentage, 2)
    }


print("OceanEye AI confidence classification module loaded.")
