
import streamlit as st
import cv2
import os
import tempfile
import hashlib
import subprocess
import imageio_ffmpeg

from PIL import Image
from collections import Counter
from io import BytesIO
from datetime import datetime

from ultralytics import YOLO
from huggingface_hub import hf_hub_download

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, Image as PDFImage
)


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="OceanEye AI",
    page_icon="🌊",
    layout="wide"
)


# ---------------- SESSION STATE ----------------

if "image_result" not in st.session_state:
    st.session_state.image_result = None

if "video_result" not in st.session_state:
    st.session_state.video_result = None


# ---------------- MODEL ----------------

@st.cache_resource
def load_model():

    path = hf_hub_download(
        repo_id="FathomNet/trash-detector",
        filename="trash_mbari_09072023_640imgsz_50epochs_yolov8.pt"
    )

    return YOLO(path)


# ---------------- HELPER FUNCTIONS ----------------

def assess_pollution(trash_count, mode=None, processed_frames=0):

    if trash_count == 0:
        return "No trash detected", trash_count

    elif trash_count <= 2:
        return "Low", trash_count

    elif trash_count <= 5:
        return "Moderate", trash_count

    else:
        return "High", trash_count


def show_detection_breakdown(class_counts):

    if not class_counts:
        st.info("No objects detected at this confidence threshold.")
        return

    rows = [
        "| Object class | Count |",
        "|:---|---:|"
    ]

    for name, count in class_counts.items():
        rows.append(f"| {name} | {count} |")

    st.markdown("\n".join(rows))

    max_count = max(class_counts.values())

    st.write("**Visual Detection Counts**")

    for name, count in class_counts.items():

        st.write(f"**{name} — {count} detection(s)**")

        st.progress(count / max_count)


# ---------------- PDF REPORT ----------------

def create_pdf_report(
    title,
    file_name,
    total_detections,
    trash_count,
    class_counts,
    assessment,
    mode,
    confidence,
    extra_info="",
    annotated_image=None
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph("OceanEye AI", styles["Title"])
    )

    story.append(
        Paragraph(title, styles["Heading2"])
    )

    story.append(Spacer(1, 12))

    details = [
        ["Report date", datetime.now().strftime("%d-%m-%Y %H:%M")],
        ["Uploaded file", file_name],
        ["Analysis type", mode.title()],
        ["Confidence threshold", f"{confidence:.0%}"],
        ["Total detections", str(total_detections)],
        ["Trash detections / unique trash", str(trash_count)],
        ["Screening assessment", assessment],
        ["Additional information", extra_info or "N/A"]
    ]

    table = Table(details, colWidths=[160, 330])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(table)
    story.append(Spacer(1, 18))

    story.append(
        Paragraph("Detection Breakdown", styles["Heading2"])
    )

    if class_counts:

        rows = [["Detected class", "Count"]]

        rows.extend([
            [name, str(count)]
            for name, count in class_counts.items()
        ])

        count_table = Table(
            rows,
            colWidths=[245, 245]
        )

        count_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7)
        ]))

        story.append(count_table)

    else:

        story.append(
            Paragraph(
                "No objects were detected.",
                styles["Normal"]
            )
        )

    if annotated_image:

        story.append(Spacer(1, 18))

        story.append(
            Paragraph(
                "Annotated Detection Image",
                styles["Heading2"]
            )
        )

        image_buffer = BytesIO(annotated_image)

        pdf_image = PDFImage(
            image_buffer,
            width=450,
            height=300,
            kind="proportional"
        )

        story.append(pdf_image)

    story.append(Spacer(1, 18))

    story.append(
        Paragraph(
            "Important note: The pollution assessment is a simple "
            "AI-based screening indicator. It is not a scientifically "
            "validated measurement of actual marine pollution or "
            "environmental severity.",
            styles["Italic"]
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "Model acknowledgement: FathomNet / MBARI marine "
            "trash detection model. OceanEye AI is an academic prototype.",
            styles["Normal"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ---------------- HEADER ----------------

st.title("🌊 OceanEye AI")

st.subheader("AI-Powered Marine Trash Detection")

st.write(
    "Detect marine debris in underwater images and videos "
    "using deep learning and computer vision."
)

st.info(
    "OceanEye AI supports visual marine waste screening. "
    "Its pollution assessment is an indicative estimate, "
    "not a scientific environmental measurement."
)

with st.spinner("Loading marine detection model..."):
    model = load_model()

st.success("Marine detection model ready!")

confidence = st.slider(
    "Detection confidence threshold",
    0.10,
    0.90,
    0.25,
    0.05
)


# ---------------- TABS ----------------

tab1, tab2 = st.tabs([
    "🖼️ Image Detection",
    "🎥 Video Detection"
])


# =====================================================
# IMAGE DETECTION
# =====================================================

with tab1:

    uploaded_image = st.file_uploader(
        "Upload an ocean image",
        type=["jpg", "jpeg", "png"],
        key="image"
    )

    if uploaded_image:

        image_bytes_original = uploaded_image.getvalue()

        image_hash = hashlib.md5(
            image_bytes_original
        ).hexdigest()

        image_key = f"{image_hash}_{confidence}"

        if (
            st.session_state.image_result is None
            or st.session_state.image_result["key"] != image_key
        ):

            with st.spinner("Analysing image..."):

                image = Image.open(
                    BytesIO(image_bytes_original)
                ).convert("RGB")

                result = model.predict(
                    image,
                    conf=confidence,
                    device="cpu",
                    verbose=False
                )[0]

                detections = result.boxes

                annotated = result.plot()[:, :, ::-1]

                class_counts = Counter()

                for box in detections:

                    class_id = int(box.cls[0])
                    class_name = model.names[class_id]

                    class_counts[class_name] += 1

                total_detections = len(detections)

                trash_count = class_counts.get("trash", 0)

                assessment, _ = assess_pollution(
                    trash_count,
                    "image"
                )

                success, encoded = cv2.imencode(
                    ".jpg",
                    cv2.cvtColor(
                        annotated,
                        cv2.COLOR_RGB2BGR
                    )
                )

                image_download_bytes = (
                    encoded.tobytes() if success else None
                )

                pdf_bytes = create_pdf_report(
                    title="Image Detection Report",
                    file_name=uploaded_image.name,
                    total_detections=total_detections,
                    trash_count=trash_count,
                    class_counts=class_counts,
                    assessment=assessment,
                    mode="image",
                    confidence=confidence,
                    annotated_image=image_download_bytes
                )

                st.session_state.image_result = {
                    "key": image_key,
                    "original": image_bytes_original,
                    "annotated": annotated,
                    "class_counts": dict(class_counts),
                    "total_detections": total_detections,
                    "trash_count": trash_count,
                    "assessment": assessment,
                    "image_download": image_download_bytes,
                    "pdf": pdf_bytes
                }

        data = st.session_state.image_result

        col1, col2 = st.columns(2)

        with col1:

            st.image(
                data["original"],
                caption="Original Image",
                use_container_width=True
            )

        with col2:

            st.image(
                data["annotated"],
                caption="OceanEye AI Detection",
                use_container_width=True
            )

        st.divider()

        st.header("📊 Detection Analytics")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Total objects detected",
            data["total_detections"]
        )

        metric2.metric(
            "Marine trash detected",
            data["trash_count"]
        )

        metric3.metric(
            "Other objects",
            data["total_detections"] - data["trash_count"]
        )

        st.subheader("Detection Breakdown")

        show_detection_breakdown(data["class_counts"])

        st.divider()

        st.header("🌍 Marine Pollution Screening")

        if data["assessment"] == "No trash detected":

            st.success(
                "No marine trash was detected in this image."
            )

        elif data["assessment"] == "Low":

            st.success("Low screening indicator")

        elif data["assessment"] == "Moderate":

            st.warning("Moderate screening indicator")

        else:

            st.error("High screening indicator")

        st.write(
            f"Assessment based on {data['trash_count']} "
            "trash detection(s) in this image."
        )

        st.caption(
            "This is a heuristic indicator, not a validated "
            "pollution severity classification."
        )

        st.divider()

        st.subheader("📥 Download Results")

        if data["image_download"]:

            st.download_button(
                "⬇️ Download annotated image",
                data["image_download"],
                "oceaneye_result.jpg",
                "image/jpeg",
                on_click="ignore"
            )

        st.download_button(
            "📄 Download PDF Report",
            data["pdf"],
            "oceaneye_image_report.pdf",
            "application/pdf",
            on_click="ignore"
        )


# =====================================================
# VIDEO DETECTION WITH BYTETRACK
# =====================================================

with tab2:

    uploaded_video = st.file_uploader(
        "Upload an ocean video",
        type=["mp4", "avi", "mov"],
        key="video"
    )

    frame_step = st.selectbox(
        "Process every how many frames?",
        [1, 3, 5, 10],
        index=2
    )

    video_key = None
    video_bytes_original = None

    if uploaded_video:

        video_bytes_original = uploaded_video.getvalue()

        video_hash = hashlib.md5(
            video_bytes_original
        ).hexdigest()

        video_key = (
            f"{video_hash}_{confidence}_{frame_step}"
        )

        if st.button("▶️ Start Video Detection"):

            input_path = None
            output_path = None
            converted_path = None
            cap = None
            writer = None

            try:

                with st.spinner(
                    "Processing video. Please wait..."
                ):

                    input_suffix = os.path.splitext(
                        uploaded_video.name
                    )[1]

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=input_suffix
                    ) as temp_input:

                        temp_input.write(video_bytes_original)

                        input_path = temp_input.name

                    cap = cv2.VideoCapture(input_path)

                    if not cap.isOpened():

                        raise RuntimeError(
                            "Could not open the uploaded video."
                        )

                    fps = cap.get(cv2.CAP_PROP_FPS)

                    width = int(
                        cap.get(cv2.CAP_PROP_FRAME_WIDTH)
                    )

                    height = int(
                        cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
                    )

                    fps = fps if fps > 0 else 25

                    if width <= 0 or height <= 0:

                        raise RuntimeError(
                            "Invalid video dimensions."
                        )

                    output_file = tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".mp4"
                    )

                    output_path = output_file.name

                    output_file.close()

                    writer = cv2.VideoWriter(
                        output_path,
                        cv2.VideoWriter_fourcc(*"mp4v"),
                        max(1, fps / frame_step),
                        (width, height)
                    )

                    if not writer.isOpened():

                        raise RuntimeError(
                            "Could not initialize video output."
                        )

                    frame_count = 0
                    processed = 0

                    counts = Counter()

                    unique_tracks = set()

                    untracked_detections = 0

                    progress = st.progress(0)

                    status = st.empty()

                    total = max(
                        int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                        1
                    )

                    while True:

                        ret, frame = cap.read()

                        if not ret:
                            break

                        if frame_count % frame_step == 0:

                            result = model.track(
                                frame,
                                conf=confidence,
                                device="cpu",
                                persist=True,
                                tracker="bytetrack.yaml",
                                verbose=False
                            )[0]

                            writer.write(result.plot())

                            for box in result.boxes:

                                class_id = int(box.cls[0])

                                class_name = model.names[class_id]

                                counts[class_name] += 1

                                if box.id is not None:

                                    track_id = int(box.id[0])

                                    unique_tracks.add(
                                        (class_name, track_id)
                                    )

                                else:

                                    untracked_detections += 1

                            processed += 1

                        frame_count += 1

                        if frame_count % 10 == 0:

                            progress.progress(
                                min(frame_count / total, 1.0)
                            )

                            status.write(
                                f"Processed {frame_count} "
                                f"of {total} frames"
                            )

                    cap.release()
                    cap = None

                    writer.release()
                    writer = None

                    progress.progress(1.0)

                    status.empty()

                    if not os.path.exists(output_path):

                        raise RuntimeError(
                            "Processed video was not generated."
                        )

                    # -------------------------------------
                    # CONVERT VIDEO TO H.264 MP4
                    # -------------------------------------

                    converted_path = output_path.replace(
                        ".mp4",
                        "_h264.mp4"
                    )

                    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

                    subprocess.run(
                        [
                            ffmpeg_exe,
                            "-y",
                            "-i", output_path,
                            "-c:v", "libx264",
                            "-preset", "fast",
                            "-crf", "23",
                            "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart",
                            "-an",
                            converted_path
                        ],
                        check=True,
                        capture_output=True
                    )

                    if (
                        not os.path.exists(converted_path)
                        or os.path.getsize(converted_path) == 0
                    ):

                        raise RuntimeError(
                            "H.264 video conversion failed."
                        )

                    with open(converted_path, "rb") as file:

                        processed_video_bytes = file.read()

                    if not processed_video_bytes:

                        raise RuntimeError(
                            "Processed video is empty."
                        )

                    # -------------------------------------
                    # VIDEO ANALYTICS
                    # -------------------------------------

                    total_detections = sum(counts.values())

                    trash_count = counts.get("trash", 0)

                    unique_counts = Counter(
                        class_name
                        for class_name, track_id in unique_tracks
                    )

                    unique_total = sum(unique_counts.values())

                    unique_trash = unique_counts.get("trash", 0)

                    assessment, _ = assess_pollution(
                        unique_trash,
                        "video"
                    )

                    # -------------------------------------
                    # PDF REPORT
                    # -------------------------------------

                    pdf_bytes = create_pdf_report(
                        title="Video Detection Report",
                        file_name=uploaded_video.name,
                        total_detections=total_detections,
                        trash_count=unique_trash,
                        class_counts=unique_counts,
                        assessment=assessment,
                        mode="video",
                        confidence=confidence,
                        extra_info=(
                            f"{processed} processed frames; "
                            f"{total_detections} frame-level detections; "
                            f"{unique_trash} estimated unique trash objects; "
                            f"{untracked_detections} detections without "
                            "tracking IDs"
                        )
                    )

                    # -------------------------------------
                    # SAVE RESULTS IN SESSION STATE
                    # -------------------------------------

                    st.session_state.video_result = {
                        "key": video_key,
                        "video": processed_video_bytes,
                        "pdf": pdf_bytes,
                        "processed": processed,
                        "total_detections": total_detections,
                        "trash_count": trash_count,
                        "unique_counts": dict(unique_counts),
                        "unique_total": unique_total,
                        "unique_trash": unique_trash,
                        "untracked": untracked_detections,
                        "assessment": assessment
                    }

                st.success(
                    "Video detection and tracking completed!"
                )

            except Exception as error:

                st.error(
                    f"Video processing failed: {error}"
                )

                st.session_state.video_result = None

            finally:

                if cap is not None:
                    cap.release()

                if writer is not None:
                    writer.release()

                for path in [
                    input_path,
                    output_path,
                    converted_path
                ]:

                    if path and os.path.exists(path):

                        try:
                            os.remove(path)
                        except OSError:
                            pass

    # -------------------------------------
    # DISPLAY SAVED VIDEO RESULTS
    # -------------------------------------

    if (
        uploaded_video
        and st.session_state.video_result is not None
        and st.session_state.video_result["key"] == video_key
    ):

        data = st.session_state.video_result

        st.success("Video analysis results are ready.")

        st.subheader("🎬 Processed Video")

        st.video(
            data["video"],
            format="video/mp4"
        )

        st.download_button(
            "⬇️ Download processed video",
            data["video"],
            "oceaneye_video.mp4",
            "video/mp4",
            on_click="ignore"
        )

        st.divider()

        st.header("📊 Video Analytics")

        metric1, metric2, metric3, metric4 = st.columns(4)

        metric1.metric(
            "Frames processed",
            data["processed"]
        )

        metric2.metric(
            "Frame detections",
            data["total_detections"]
        )

        metric3.metric(
            "Trash detections",
            data["trash_count"]
        )

        metric4.metric(
            "Estimated unique trash",
            data["unique_trash"]
        )

        st.subheader("🎯 Unique Object Tracking")

        st.write(
            f"**Unique objects tracked:** {data['unique_total']}"
        )

        st.write(
            f"**Unique trash objects:** {data['unique_trash']}"
        )

        st.write(
            f"**Detections without tracking IDs:** "
            f"{data['untracked']}"
        )

        if data["unique_counts"]:

            st.write("**Unique tracked objects by class:**")

            show_detection_breakdown(
                data["unique_counts"]
            )

        else:

            st.info(
                "No objects received tracking IDs. "
                "Try a different video or confidence threshold."
            )

        st.caption(
            "Unique-object counts are estimates based on ByteTrack IDs. "
            "Tracking may assign a new ID when an object disappears, "
            "is obscured, or cannot be matched across frames."
        )

        st.divider()

        st.header("🌍 Marine Pollution Screening")

        if data["assessment"] == "No trash detected":

            st.success(
                "No marine trash objects were tracked in the video."
            )

        elif data["assessment"] == "Low":

            st.success("Low screening indicator")

        elif data["assessment"] == "Moderate":

            st.warning("Moderate screening indicator")

        else:

            st.error("High screening indicator")

        st.write(
            f"Assessment based on {data['unique_trash']} "
            "estimated unique trash object(s)."
        )

        st.caption(
            "Video screening is based on estimated unique tracked "
            "trash objects, not repeated frame-level detections. "
            "This is a heuristic indicator, not a scientifically "
            "validated pollution measurement."
        )

        st.divider()

        st.subheader("📄 Download Video Report")

        st.download_button(
            "📄 Download PDF Report",
            data["pdf"],
            "oceaneye_video_report.pdf",
            "application/pdf",
            on_click="ignore"
        )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "OceanEye AI | Marine Trash Detection | "
    "Powered by YOLOv8, ByteTrack and FathomNet"
)
