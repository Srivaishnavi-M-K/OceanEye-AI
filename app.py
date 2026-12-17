
import streamlit as st
import cv2
import torch
import tempfile
import os
import numpy as np
from PIL import Image
from collections import Counter
from ultralytics import YOLO
from huggingface_hub import hf_hub_download

st.set_page_config(
    page_title="OceanEye AI",
    page_icon="🌊",
    layout="wide"
)

@st.cache_resource
def load_model():
    path = hf_hub_download(
        repo_id="FathomNet/trash-detector",
        filename="trash_mbari_09072023_640imgsz_50epochs_yolov8.pt"
    )
    return YOLO(path)

st.title("🌊 OceanEye AI")
st.subheader("AI-Powered Marine Trash Detection")
st.write(
    "Detect marine debris in images and videos using "
    "deep learning and computer vision."
)

with st.spinner("Loading marine detection model..."):
    model = load_model()

st.success("Marine detection model ready!")

confidence = st.slider(
    "Detection confidence threshold",
    0.10, 0.90, 0.25, 0.05
)

tab1, tab2 = st.tabs(["🖼️ Image Detection", "🎥 Video Detection"])

with tab1:
    uploaded_image = st.file_uploader(
        "Upload an ocean image",
        type=["jpg", "jpeg", "png"],
        key="image"
    )

    if uploaded_image:
        image = Image.open(uploaded_image).convert("RGB")
        results = model.predict(
            image,
            conf=confidence,
            device="cpu",
            verbose=False
        )

        annotated = results[0].plot()[:, :, ::-1]
        detections = results[0].boxes

        col1, col2 = st.columns(2)

        with col1:
            st.image(image, caption="Original Image",
                     use_container_width=True)

        with col2:
            st.image(annotated, caption="OceanEye AI Detection",
                     use_container_width=True)

        st.metric("Objects detected", len(detections))

        if len(detections):
            for box in detections:
                class_id = int(box.cls[0])
                score = float(box.conf[0])
                st.write(
                    f"**{model.names[class_id]}** — "
                    f"Confidence: {score:.2%}"
                )
        else:
            st.info("No objects detected at this confidence threshold.")

        success, encoded = cv2.imencode(
            ".jpg", cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)
        )
        if success:
            st.download_button(
                "Download detected image",
                encoded.tobytes(),
                "oceaneye_result.jpg",
                "image/jpeg"
            )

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

    if uploaded_video and st.button("Start Video Detection"):
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=".mp4"
        ) as temp_input:
            temp_input.write(uploaded_video.read())
            input_path = temp_input.name

        cap = cv2.VideoCapture(input_path)

        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        fps = fps if fps > 0 else 25

        output_path = tempfile.NamedTemporaryFile(
            delete=False, suffix=".mp4"
        ).name

        writer = cv2.VideoWriter(
            output_path,
            cv2.VideoWriter_fourcc(*"mp4v"),
            max(1, fps / frame_step),
            (width, height)
        )

        frame_count = 0
        processed = 0
        counts = Counter()
        progress = st.progress(0)
        status = st.empty()

        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        total = max(total, 1)

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % frame_step == 0:
                result = model.predict(
                    frame,
                    conf=confidence,
                    device="cpu",
                    verbose=False
                )[0]

                annotated = result.plot()
                writer.write(annotated)

                for box in result.boxes:
                    class_id = int(box.cls[0])
                    counts[model.names[class_id]] += 1

                processed += 1

            frame_count += 1
            if frame_count % 10 == 0:
                progress.progress(min(frame_count / total, 1.0))
                status.write(f"Processed {frame_count} frames")

        cap.release()
        writer.release()
        progress.progress(1.0)

        st.success("Video detection completed!")

        if os.path.getsize(output_path) > 0:
            st.video(output_path)

            with open(output_path, "rb") as file:
                st.download_button(
                    "Download processed video",
                    file.read(),
                    "oceaneye_video.mp4",
                    "video/mp4"
                )

        st.metric("Frames processed", processed)
        st.write("Detection summary (frame-level detections):")
        st.json(dict(counts))

        os.remove(input_path)
        os.remove(output_path)

st.divider()
st.caption(
    "OceanEye AI | Marine Trash Detection | "
    "Powered by YOLOv8 and FathomNet"
)
