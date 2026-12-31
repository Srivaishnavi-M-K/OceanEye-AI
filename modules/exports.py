
import pandas as pd
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def _safe(value, default="Not available"):
    if value is None or value == "":
        return default
    return str(value)


def _paragraph(value, style):
    return Paragraph(escape(_safe(value)), style)


def _screening_text(screening):
    if isinstance(screening, dict):
        return ", ".join(
            f"{key}: {value}"
            for key, value in screening.items()
        )
    return _safe(screening)


def export_analysis_csv(results):
    rows = []

    for detection in results.get("detections", []):
        rows.append({
            "class": detection.get("class_name"),
            "confidence": detection.get("confidence"),
            "confidence_category": detection.get("confidence_category"),
            "bounding_box": detection.get("box")
        })

    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")


def export_history_csv(history):
    return pd.DataFrame(history).to_csv(index=False).encode("utf-8")


def export_video_csv(results):
    rows = []

    for detection in results.get("detection_records", []):
        rows.append({
            "frame_number": detection.get("frame_number"),
            "timestamp_seconds": detection.get("timestamp_seconds"),
            "class_name": detection.get("class_name"),
            "confidence": detection.get("confidence"),
            "confidence_percent": detection.get("confidence_percent"),
            "confidence_category": detection.get("confidence_category"),
            "track_id": detection.get("track_id"),
            "is_trash": detection.get("is_trash"),
            "bounding_box": detection.get("bounding_box")
        })

    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")


def generate_pdf_report(
    results,
    analysis_type="image",
    legacy=False
):
    """
    Generate an image or video report.
    Accepts either live analysis results or a saved report snapshot.
    """

    if not isinstance(results, dict):
        raise TypeError("Report data must be a dictionary.")

    # Support both direct results and historical snapshots.
    data = results.get("report_data") or results

    if not isinstance(data, dict):
        data = results

    analysis_type = data.get("analysis_type", analysis_type)

    if analysis_type not in ("image", "video"):
        analysis_type = "image"

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=17 * mm,
        bottomMargin=17 * mm
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11
    ))

    story = []

    story.append(Paragraph(
        "OceanEye AI - Analysis Report",
        styles["Title"]
    ))

    story.append(Paragraph(
        f"{analysis_type.title()} Detection",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles["Normal"]
    ))

    story.append(Spacer(1, 10))

    if legacy or not results.get("report_data") and "report_version" not in data:
        story.append(Paragraph(
            "Historical summary report: detailed detection records "
            "were not stored for this older analysis.",
            styles["SmallText"]
        ))
        story.append(Spacer(1, 8))

    # -----------------------------------------------------
    # SUMMARY
    # -----------------------------------------------------

    story.append(Paragraph("Analysis Summary", styles["Heading2"]))

    total = data.get("total_detections", 0)

    trash = (
        data.get("trash_count", data.get("trash_detections", 0))
        if analysis_type == "image"
        else data.get("trash_detections", 0)
    )

    other = (
        data.get("other_count", data.get("other_detections", 0))
        if analysis_type == "image"
        else data.get("other_detections", 0)
    )

    summary = [
        ["Metric", "Value"],
        ["Analysis type", analysis_type.title()],
        ["Total detections", _safe(total)],
        ["Marine trash detections", _safe(trash)],
        ["Other detections", _safe(other)],
        ["Confidence threshold", _safe(data.get("confidence_threshold"))],
        ["Screening assessment", _screening_text(
            data.get("pollution_screening", data.get("screening_level"))
        )]
    ]

    table = Table(summary, colWidths=[75 * mm, 90 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174A5B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))
    story.append(table)
    story.append(Spacer(1, 12))

    # -----------------------------------------------------
    # VIDEO-SPECIFIC STATISTICS
    # -----------------------------------------------------

    if analysis_type == "video":

        story.append(Paragraph(
            "Video Processing Statistics",
            styles["Heading2"]
        ))

        video_fields = [
            ("Frames processed", "frames_processed"),
            ("Total video frames", "total_frames"),
            ("Frame interval", "frame_interval"),
            ("Estimated unique trash", "estimated_unique_trash"),
            ("Unique tracked IDs", "unique_ids"),
            ("Duration (seconds)", "duration"),
            ("Resolution", "resolution"),
            ("Width", "width"),
            ("Height", "height"),
            ("FPS", "fps"),
            ("Processing time (seconds)", "processing_time"),
            ("Output codec", "output_codec"),
            ("Detection mode", "detection_mode"),
            ("Untracked detections", "untracked_detections"),
            ("Removed detections", "removed_detections")
        ]

        video_rows = [["Statistic", "Value"]]

        for label, key in video_fields:
            if key in data:
                video_rows.append([label, _safe(data.get(key))])

        if len(video_rows) > 1:
            video_table = Table(
                video_rows,
                colWidths=[75 * mm, 90 * mm]
            )
            video_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174A5B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6)
            ]))
            story.append(video_table)
        else:
            story.append(Paragraph(
                "Detailed video statistics are unavailable for this record.",
                styles["BodyText"]
            ))

        story.append(Spacer(1, 12))

    # -----------------------------------------------------
    # CLASS BREAKDOWN
    # -----------------------------------------------------

    story.append(Paragraph(
        "Detection Class Breakdown",
        styles["Heading2"]
    ))

    class_counts = data.get("class_counts", {}) or {}

    if class_counts:
        class_rows = [["Class", "Count"]]

        for class_name, count in class_counts.items():
            class_rows.append([str(class_name), str(count)])

        class_table = Table(
            class_rows,
            colWidths=[75 * mm, 90 * mm]
        )
        class_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174A5B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))
        story.append(class_table)
    else:
        story.append(Paragraph(
            "Class-level breakdown is unavailable.",
            styles["BodyText"]
        ))

    story.append(Spacer(1, 12))

    # -----------------------------------------------------
    # DETECTION DETAILS
    # -----------------------------------------------------

    detections = (
        data.get("detections", [])
        if analysis_type == "image"
        else data.get("detection_records", [])
    )

    story.append(Paragraph(
        "Individual Detection Details",
        styles["Heading2"]
    ))

    if detections:

        detection_rows = [[
            "Class",
            "Confidence",
            "Track ID" if analysis_type == "video" else "Bounding box"
        ]]

        for detection in detections[:500]:

            class_name = detection.get("class_name", "Unknown")

            confidence = detection.get(
                "confidence_percent",
                detection.get("confidence", "N/A")
            )

            if isinstance(confidence, (int, float)):
                if confidence <= 1:
                    confidence = f"{confidence * 100:.2f}%"
                else:
                    confidence = f"{confidence:.2f}%"

            detail = (
                detection.get("track_id")
                if analysis_type == "video"
                else detection.get("box", detection.get("bounding_box"))
            )

            detection_rows.append([
                str(class_name),
                str(confidence),
                _safe(detail)
            ])

        detection_table = Table(
            detection_rows,
            colWidths=[45 * mm, 40 * mm, 80 * mm],
            repeatRows=1
        )

        detection_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174A5B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ]))

        story.append(detection_table)

        if len(detections) > 500:
            story.append(Paragraph(
                "Only the first 500 detections are displayed in this PDF.",
                styles["SmallText"]
            ))

    else:
        story.append(Paragraph(
            "Detailed detection records are unavailable for this analysis.",
            styles["BodyText"]
        ))

    story.append(Spacer(1, 14))

    # -----------------------------------------------------
    # LIMITATIONS AND ATTRIBUTION
    # -----------------------------------------------------

    story.append(Paragraph(
        "Important Scientific Limitations",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        "OceanEye AI is an academic prototype for visual marine-waste "
        "screening. Model predictions may contain false positives and "
        "false negatives. Confidence scores are not probabilities of "
        "scientific certainty. Screening categories are heuristic "
        "indicators and must not be interpreted as measured pollution "
        "levels or verified environmental conditions.",
        styles["SmallText"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "Tracking estimates may be affected by object movement, "
        "occlusion and changes in visibility. Estimated unique objects "
        "are not guaranteed counts of distinct physical objects.",
        styles["SmallText"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "Model: FathomNet Trash Detector | Architecture: YOLOv8x | "
        "Model developers: MBARI researchers | Source: FathomNet | "
        "Attribution license stated in project materials: CC BY 4.0.",
        styles["SmallText"]
    ))

    document.build(story)

    output.seek(0)
    return output.getvalue()
