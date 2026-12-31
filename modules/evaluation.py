"""
OceanEye AI - Scientific Evaluation Module

Evaluates binary marine-trash predictions against
human-verified ground-truth labels.

Positive class: Trash (1)
Negative class: Non-trash (0)

Metrics are valid only for the supplied labelled samples.
"""


def normalize_labels(labels, label_type="labels"):

    if labels is None:
        raise ValueError(f"{label_type} cannot be empty.")

    normalized = []

    for index, value in enumerate(labels):

        if value is None:
            raise ValueError(
                f"Missing {label_type} at sample {index + 1}."
            )

        value = str(value).strip().lower()

        if value in {"1", "trash", "positive"}:
            normalized.append(1)

        elif value in {"0", "non-trash", "nontrash", "negative"}:
            normalized.append(0)

        else:
            raise ValueError(
                f"Invalid {label_type} at sample {index + 1}: "
                f"'{value}'. Use trash/non-trash or 1/0."
            )

    return normalized


def evaluate_predictions(ground_truth, predictions):

    ground_truth = normalize_labels(
        ground_truth,
        "Ground-truth labels"
    )

    predictions = normalize_labels(
        predictions,
        "Prediction labels"
    )

    if not ground_truth:
        raise ValueError("Ground-truth labels cannot be empty.")

    if len(ground_truth) != len(predictions):
        raise ValueError(
            "Ground-truth and prediction lengths must match."
        )

    # Calculate the confusion matrix directly.
    tn = fp = fn = tp = 0

    for actual, predicted in zip(ground_truth, predictions):

        if actual == 1 and predicted == 1:
            tp += 1
        elif actual == 0 and predicted == 0:
            tn += 1
        elif actual == 0 and predicted == 1:
            fp += 1
        else:
            fn += 1

    total = len(ground_truth)

    accuracy = (tp + tn) / total

    precision = (
        tp / (tp + fp)
        if (tp + fp) > 0 else 0.0
    )

    recall = (
        tp / (tp + fn)
        if (tp + fn) > 0 else 0.0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0 else 0.0
    )

    specificity = (
        tn / (tn + fp)
        if (tn + fp) > 0 else 0.0
    )

    matrix = [
        [tn, fp],
        [fn, tp]
    ]

    return {
        "total_samples": total,
        "true_positives": int(tp),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "accuracy": round(float(accuracy), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1_score": round(float(f1), 4),
        "specificity": round(float(specificity), 4),
        "confusion_matrix": matrix,
        "class_order": ["Non-trash", "Trash"],
        "positive_class": "Trash",
        "evaluation_scope": (
            "Metrics describe only the supplied labelled samples."
        )
    }


def evaluate_csv_rows(rows):

    if rows is None or len(rows) == 0:
        raise ValueError("The CSV contains no evaluation samples.")

    required_columns = {"ground_truth", "prediction"}

    if not required_columns.issubset(set(rows.columns)):
        raise ValueError(
            "CSV must contain 'ground_truth' and 'prediction' columns."
        )

    ground_truth = rows["ground_truth"].tolist()
    predictions = rows["prediction"].tolist()

    return evaluate_predictions(
        ground_truth,
        predictions
    )


print("OceanEye AI scientific evaluation module loaded.")
