
import os
import tempfile
import hashlib
from pathlib import Path
from io import BytesIO

import streamlit as st
import pandas as pd
from PIL import Image

from config import model_config as config


from modules.ai_assistant import (
    RuleBasedOceanEyeAssistant,
    OceanEyeAssistant
)
from modules.database import OceanEyeDatabase
from modules.analytics import AnalyticsManager
from modules.mapping import MappingManager
from modules.explainability import explain_image_results
from modules.evaluation import evaluate_predictions
from modules.history import HistoryManager
from modules.exports import (
    export_analysis_csv,
    export_history_csv,
    generate_pdf_report
)


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="OceanEye AI",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 OceanEye AI")
st.caption("AI-Powered Marine Trash Detection and Analysis")


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

if "oceaneye_database" not in st.session_state:
    st.session_state.oceaneye_database = OceanEyeDatabase()

if "analytics" not in st.session_state:
    st.session_state.analytics = AnalyticsManager(
        st.session_state.oceaneye_database
    )

if "mapping" not in st.session_state:
    st.session_state.mapping = MappingManager(
        st.session_state.oceaneye_database
    )

if "history" not in st.session_state:
    st.session_state.history = HistoryManager(
        st.session_state.oceaneye_database
    )

if "offline_assistant" not in st.session_state:
    st.session_state.offline_assistant = RuleBasedOceanEyeAssistant()

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if "image_result" not in st.session_state:
    st.session_state.image_result = None

if "video_result" not in st.session_state:
    st.session_state.video_result = None

if "evaluation_result" not in st.session_state:
    st.session_state.evaluation_result = None


# ---------------------------------------------------------
# MODEL LOADING
# ---------------------------------------------------------

@st.cache_resource(show_spinner="Loading OceanEye AI model...")
def get_model():
    # Heavy libraries load only when detection is requested.
    from modules.model_loader import load_model
    return load_model()


def show_model_status():
    try:
        model, device = get_model()
        st.sidebar.success("Detection model loaded")
        st.sidebar.caption(f"Model: {config.MODEL_NAME}")
        st.sidebar.caption(f"Device: {device}")
        return model
    except Exception as error:
        st.sidebar.error("Model could not be loaded.")
        st.sidebar.exception(error)
        return None


# ---------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    [
        "Home",
        "Image Detection",
        "Video Detection",
        "Analytics",
        "Geographical Mapping",
        "AI Assistant",
        "Explainability",
        "Scientific Evaluation",
        "Analysis History",
        "About"
    ]
)

st.sidebar.divider()
st.sidebar.caption("OceanEye AI | Academic Prototype")


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def record_analysis(analysis_type, results):
    """Save completed analyses in the session's analytics and history."""

    st.session_state.analytics.add_analysis(
        analysis_type,
        results
    )

    st.session_state.history.add_record(
        analysis_type,
        results
    )


def show_detection_metrics(results):
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total detections",
        results.get("total_detections", 0)
    )

    col2.metric(
        "Marine trash",
        results.get("trash_count", 0)
    )

    col3.metric(
        "Other detections",
        results.get("other_count", 0)
    )


def show_class_counts(class_counts):
    import plotly.express as px
    if not class_counts:
        st.info("No objects were detected.")
        return

    st.subheader("Detection breakdown")

    df = pd.DataFrame(
        list(class_counts.items()),
        columns=["Class", "Count"]
    )

    st.dataframe(df, use_container_width=True, hide_index=True)

    fig = px.bar(
        df,
        x="Class",
        y="Count",
        title="Objects detected by class"
    )

    st.plotly_chart(fig, use_container_width=True)


def show_screening(screening):
    st.subheader("🌍 Marine Pollution Screening")

    st.write(f"**Screening indicator:** {screening}")

    st.caption(
        "This is a heuristic screening indicator based on detected "
        "trash counts. It is not a scientifically validated measurement "
        "of pollution severity."
    )


def show_optional_exports(results, analysis_type="image"):
    st.subheader("Optional downloads")

    col1, col2 = st.columns(2)

    with col1:
        try:
            csv_data = export_analysis_csv(results)

            st.download_button(
                "Download analysis CSV",
                data=csv_data,
                file_name=f"oceaneye_{analysis_type}_analysis.csv",
                mime="text/csv",
                key=f"{analysis_type}_csv_download"
            )
        except Exception as error:
            st.warning(f"CSV export unavailable: {error}")

    with col2:
        try:
            pdf_data = generate_pdf_report(
                results,
                analysis_type=analysis_type
            )

            st.download_button(
                "Download PDF report",
                data=pdf_data,
                file_name=f"oceaneye_{analysis_type}_report.pdf",
                mime="application/pdf",
                key=f"{analysis_type}_pdf_download"
            )
        except Exception as error:
            st.warning(f"PDF export unavailable: {error}")


# ---------------------------------------------------------
# HOME
# ---------------------------------------------------------

if page == "Home":

    st.title("🌊 Welcome to OceanEye AI")

    st.write(
        """
        **OceanEye AI – AI-Powered Marine Trash Detection**

        An academic prototype that explores the use of artificial
        intelligence and computer vision to identify marine trash
        and marine-related objects in underwater images and videos.
        """
    )

    st.divider()

    st.subheader("🚀 Project Capabilities")

    features = [
        (
            "🖼️ Image Detection",
            "Identify marine trash and marine-life objects in uploaded images, "
            "with adjustable confidence thresholds and annotated results."
        ),
        (
            "🎥 Video Detection",
            "Analyze video frames, track objects using ByteTrack, and estimate "
            "unique detected objects."
        ),
        (
            "📊 Analytics Dashboard",
            "Explore detection statistics, class distributions, screening "
            "indicators and analysis trends."
        ),
        (
            "🌍 Geographical Mapping",
            "Associate analyses with user-provided coordinates, place searches, "
            "device location or available image GPS metadata."
        ),
        (
            "🤖 AI Assistant",
            "Explore marine pollution, marine ecosystems and project-related "
            "questions using the offline assistant or an optional OpenAI API."
        ),
        (
            "🔍 Model Explainability",
            "Understand predicted classes, confidence scores, bounding boxes "
            "and detection interpretations."
        ),
        (
            "🧪 Scientific Evaluation",
            "Evaluate predictions against user-provided ground-truth labels "
            "using classification metrics and a confusion matrix."
        ),
        (
            "📚 Analysis History",
            "Browse, search, filter and manage previously saved image and "
            "video analyses."
        ),
        (
            "📄 Report Generation",
            "Export analysis reports as PDFs, history as CSV files, and "
            "individual or bulk historical reports as ZIP archives."
        )
    ]

    for heading, description in features:
        with st.container(border=True):
            st.markdown(f"**{heading}**")
            st.write(description)

    st.divider()

    st.subheader("⚙️ How OceanEye AI Works")

    st.markdown(
        """
        1. Upload an underwater image or video.
        2. Select the desired detection confidence threshold.
        3. Run the marine detection model.
        4. Review annotated predictions and detection statistics.
        5. Explore analytics, explainability and optional geographical records.
        6. Ask questions using the AI Assistant or evaluate predictions
           against verified ground-truth data.
        7. Save and export analysis reports.
        """
    )

    st.info(
        "Select a section from the sidebar to begin. "
        "The detection model loads when image or video analysis is started."
    )

    st.caption(
        "OceanEye AI is an academic prototype. Detection predictions and "
        "pollution screening indicators should not be treated as verified "
        "scientific environmental measurements."
    )


elif page == "Image Detection":

    from modules.image_detection import detect_image
    st.header("🖼️ Marine Trash Image Detection")

    uploaded_image = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png"],
        key="image_upload"
    )

    confidence = st.slider(
        "Detection confidence threshold",
        min_value=0.01,
        max_value=0.90,
        value=0.10,
        step=0.01,
        key="image_confidence",
        help="Lower values show more predictions, including uncertain ones."
    )

    if uploaded_image is not None:

        image_bytes = uploaded_image.getvalue()

        image_hash = hashlib.sha256(
            image_bytes
        ).hexdigest()

        current_signature = (
            image_hash,
            round(float(confidence), 2)
        )

        original_image = Image.open(
            BytesIO(image_bytes)
        ).convert("RGB")

        st.image(
            original_image,
            caption="Uploaded image",
            use_container_width=True
        )

        previous_signature = st.session_state.get(
            "image_result_signature"
        )

        # Clear outdated results immediately.
        if previous_signature != current_signature:

            st.session_state.image_result = None
            st.session_state.image_result_signature = None

        if st.button(
            "Analyze image",
            type="primary",
            key="analyze_image_button"
        ):

            model = get_model()[0]

            with st.spinner("Analyzing image..."):

                results = detect_image(
                    model,
                    original_image,
                    confidence=confidence
                )

                st.session_state.image_result = results

                st.session_state.image_result_signature = (
                    current_signature
                )

                record_analysis("image", results)

            st.success("Image analysis completed!")

        # Display only results matching current inputs.
        results = st.session_state.get("image_result")

        if (
            results is not None
            and st.session_state.get("image_result_signature")
            == current_signature
        ):

            st.divider()
            st.subheader("Detection results")

            st.image(
                results["annotated_image"],
                caption="Annotated image",
                use_container_width=True
            )

            show_detection_metrics(results)

            show_class_counts(
                results.get("class_counts", {})
            )

            show_screening(
                results.get(
                    "pollution_screening",
                    "Not available"
                )
            )

            st.subheader("Individual detections")

            if results.get("detections"):

                detection_rows = []

                for detection in results["detections"]:

                    detection_rows.append({
                        "Class": detection.get("class_name"),
                        "Confidence (%)": detection.get(
                            "confidence_percent"
                        ),
                        "Confidence category": detection.get(
                            "confidence_category"
                        ),
                        "Bounding box": detection.get("box")
                    })

                st.dataframe(
                    pd.DataFrame(detection_rows),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No objects were detected at this confidence threshold."
                )

            show_optional_exports(results, "image")

        else:

            st.info(
                "Your image or confidence setting has changed. "
                "Click 'Analyze image' to generate updated results."
            )

    else:

        st.session_state.image_result = None
        st.session_state.image_result_signature = None

        st.info("Upload an image to begin detection.")



elif page == "Video Detection":

    import pandas as pd
    from modules.exports import export_video_csv, generate_pdf_report
    from modules.video_detection import (
        process_video,
        convert_to_browser_mp4
    )

    st.header("🎥 Marine Trash Video Detection")
    st.write("Upload a marine video to detect and track trash objects.")

    uploaded_video = st.file_uploader(
        "Upload a video",
        type=["mp4", "avi", "mov"],
        key="video_upload"
    )

    confidence = st.slider(
        "Video confidence threshold",
        min_value=0.01,
        max_value=0.90,
        value=0.10,
        step=0.01,
        key="video_confidence"
    )

    frame_interval = st.selectbox(
        "Process every Nth frame",
        [1, 3, 5, 10],
        index=0,
        key="video_frame_interval"
    )

    detection_mode = st.selectbox(
        "Detection mode",
        [
            "Show All Predictions",
            "Reduce Uncertain Predictions"
        ],
        key="video_detection_mode"
    )

    if uploaded_video is not None:

        video_bytes_original = uploaded_video.getvalue()

        video_hash = hashlib.sha256(
            video_bytes_original
        ).hexdigest()

        current_signature = (
            video_hash,
            round(float(confidence), 2),
            frame_interval,
            detection_mode
        )

        # Clear old results whenever the video or settings change.
        previous_signature = st.session_state.get(
            "video_result_signature"
        )

        if previous_signature != current_signature:

            st.session_state.video_result = None
            st.session_state.video_result_signature = None
            st.session_state.video_original_bytes = None

            st.info(
                "The uploaded video or analysis settings changed. "
                "Please analyze the video again."
            )

        # Convert original video only once per uploaded file.
        if (
            st.session_state.get("video_preview_hash") != video_hash
            or st.session_state.get("video_original_preview_bytes") is None
        ):

            st.session_state.video_original_preview_bytes = None
            st.session_state.video_preview_hash = None

            preview_input_path = None
            preview_output_path = None

            try:

                suffix = Path(uploaded_video.name).suffix or ".mp4"

                with tempfile.NamedTemporaryFile(
                    suffix=suffix,
                    delete=False
                ) as temporary_file:

                    temporary_file.write(video_bytes_original)
                    preview_input_path = temporary_file.name

                with st.spinner(
                    "Preparing your original video for browser preview..."
                ):

                    preview_output_path = convert_to_browser_mp4(
                        preview_input_path
                    )

                    with open(preview_output_path, "rb") as preview_file:
                        preview_bytes = preview_file.read()

                st.session_state.video_original_preview_bytes = preview_bytes
                st.session_state.video_preview_hash = video_hash

            except Exception as error:
                st.error(
                    f"Could not prepare the original video preview: {error}"
                )

            finally:

                for temporary_path in [
                    preview_input_path,
                    preview_output_path
                ]:

                    if (
                        temporary_path
                        and os.path.exists(temporary_path)
                    ):
                        os.remove(temporary_path)

        st.subheader("Original uploaded video")

        original_preview = st.session_state.get(
            "video_original_preview_bytes"
        )

        if original_preview:
            st.video(original_preview, format="video/mp4")
            st.caption(f"File: {uploaded_video.name}")
        else:
            st.warning(
                "Original video preview is unavailable. "
                "Check that the uploaded video is valid."
            )

        if st.button("Analyze video", type="primary"):

            model_result = get_model()
            model = model_result[0] if model_result else None

            if model is None:
                st.error("The detection model could not be loaded.")

            else:

                video_path = None

                try:

                    suffix = Path(uploaded_video.name).suffix or ".mp4"

                    with tempfile.NamedTemporaryFile(
                        suffix=suffix,
                        delete=False
                    ) as temporary_file:

                        temporary_file.write(video_bytes_original)
                        video_path = temporary_file.name

                    status = st.empty()
                    status.info("Preparing video analysis. Please wait...")

                    with st.spinner(
                        "Detecting and tracking marine objects..."
                    ):

                        results = process_video(
                            model=model,
                            video_path=video_path,
                            confidence=confidence,
                            frame_interval=frame_interval,
                            detection_mode=detection_mode
                        )

                    st.session_state.video_result = results
                    st.session_state.video_result_signature = current_signature
                    st.session_state.video_original_bytes = original_preview

                    record_analysis("video", results)

                    status.success("Video analysis completed!")

                except Exception as error:
                    st.error(f"Video analysis failed: {error}")

                finally:

                    if video_path and os.path.exists(video_path):
                        os.remove(video_path)

        results = st.session_state.get("video_result")

        # Display only results belonging to the current video and settings.
        if (
            results is not None
            and st.session_state.get("video_result_signature")
            == current_signature
        ):

            st.divider()
            st.subheader("Video comparison")

            output_path = results.get("output_video")

            if output_path and os.path.exists(output_path):

                with open(output_path, "rb") as video_file:
                    processed_video_bytes = video_file.read()

                original_col, processed_col = st.columns(2)

                with original_col:
                    st.markdown("**Original video**")

                    if original_preview:
                        st.video(original_preview, format="video/mp4")
                    else:
                        st.warning("Original video preview unavailable.")

                with processed_col:
                    st.markdown("**AI-processed video**")
                    st.video(
                        processed_video_bytes,
                        format="video/mp4"
                    )

                st.caption(
                    "Both previews use browser-compatible H.264 MP4 encoding."
                )

                with st.expander("Download processed video"):
                    st.download_button(
                        "Download processed video",
                        data=processed_video_bytes,
                        file_name="oceaneye_processed_video.mp4",
                        mime="video/mp4",
                        key="processed_video_download"
                    )

            else:
                st.warning(
                    "The processed video file is unavailable. "
                    "Please run the analysis again."
                )

            st.divider()
            st.subheader("Video information")

            info_cols = st.columns(4)

            info_cols[0].metric(
                "Duration",
                f"{results.get('video_duration', 0):.2f} sec"
            )

            info_cols[1].metric(
                "Resolution",
                results.get("video_resolution", "N/A")
            )

            info_cols[2].metric(
                "FPS",
                results.get("video_fps", "N/A")
            )

            info_cols[3].metric(
                "Processing time",
                f"{results.get('processing_time', 0):.2f} sec"
            )

            st.subheader("Detection statistics")

            columns = st.columns(3)

            columns[0].metric(
                "Frames processed",
                results.get("frames_processed", 0)
            )

            columns[1].metric(
                "Total frame detections",
                results.get("total_detections", 0)
            )

            columns[2].metric(
                "Trash detections",
                results.get("trash_detections", 0)
            )

            columns = st.columns(3)

            columns[0].metric(
                "Other detections",
                results.get("other_detections", 0)
            )

            columns[1].metric(
                "Estimated unique trash",
                results.get("estimated_unique_trash", 0)
            )

            columns[2].metric(
                "Estimated unique objects",
                results.get("estimated_unique_objects", 0)
            )

            columns = st.columns(3)

            columns[0].metric(
                "Original frames",
                results.get("original_total_frames", 0)
            )

            columns[1].metric(
                "Detections without tracking IDs",
                results.get("detections_without_ids", 0)
            )

            columns[2].metric(
                "Confidence threshold",
                f"{results.get('confidence_threshold', 0) * 100:.0f}%"
            )

            st.write(
                "**Frame interval:**",
                results.get("frame_interval", "N/A")
            )

            st.write(
                "**Detection mode:**",
                results.get("detection_mode", "N/A")
            )

            st.write(
                "**Output codec:**",
                results.get("output_codec", "N/A")
            )

            st.subheader("Detection breakdown")
            show_class_counts(results.get("class_counts", {}))

            st.subheader("Confidence breakdown")

            confidence_counts = results.get("confidence_counts", {})

            if confidence_counts:
                st.bar_chart(confidence_counts)
            else:
                st.info("No detections available.")

            if results.get("removed_counts"):
                with st.expander("Filtered predictions"):
                    st.write(results["removed_counts"])

            st.subheader("Individual detection details")

            detection_records = results.get("detection_records", [])

            if detection_records:
                detection_df = pd.DataFrame(detection_records)

                st.dataframe(
                    detection_df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No objects were detected in this video.")

            st.caption(
                "Scientific limitation: Frame detections count predictions "
                "across processed frames. Estimated unique objects rely on "
                "tracking IDs and may not equal the actual number of physical "
                "objects. These results are not a validated pollution measurement."
            )

            st.divider()
            st.subheader("Download analysis reports")

            download_col1, download_col2 = st.columns(2)

            with download_col1:
                csv_data = export_video_csv(results)

                st.download_button(
                    "Download video CSV report",
                    data=csv_data,
                    file_name="oceaneye_video_detections.csv",
                    mime="text/csv",
                    key="video_csv_download"
                )

            with download_col2:
                pdf_data = generate_pdf_report(
                    results,
                    analysis_type="video"
                )

                st.download_button(
                    "Download video PDF report",
                    data=pdf_data,
                    file_name="oceaneye_video_report.pdf",
                    mime="application/pdf",
                    key="video_pdf_download"
                )

        elif results is None:
            st.info(
                "Upload a video and click Analyze video to begin."
            )

    else:

        st.session_state.video_result = None
        st.session_state.video_result_signature = None
        st.session_state.video_original_bytes = None
        st.session_state.video_original_preview_bytes = None
        st.session_state.video_preview_hash = None



# ANALYTICS
# ---------------------------------------------------------

elif page == "Analytics":

    import plotly.express as px
    from collections import Counter

    st.header("📊 Pollution Analytics Dashboard")

    records = st.session_state.analytics.get_history()

    if not records:
        st.info(
            "No analysis records are available yet. "
            "Complete an image or video analysis to populate this dashboard."
        )

    else:

        df = pd.DataFrame(records)
        df["timestamp"] = pd.to_datetime(
            df["timestamp"], errors="coerce"
        )
        df = df.dropna(subset=["timestamp"])

        if df.empty:
            st.warning("No records have valid timestamps.")
        else:

            st.subheader("Filter analytics")

            min_date = df["timestamp"].min().date()
            max_date = df["timestamp"].max().date()

            date_col, type_col = st.columns(2)

            with date_col:
                selected_dates = st.date_input(
                    "Analysis date range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    key="analytics_date_range"
                )

            with type_col:
                selected_type = st.selectbox(
                    "Analysis type",
                    ["All", "Image", "Video"],
                    key="analytics_type_filter"
                )

            filtered = df.copy()

            if isinstance(selected_dates, (tuple, list)):
                if len(selected_dates) == 2:
                    start_date, end_date = selected_dates
                    filtered = filtered[
                        (filtered["timestamp"].dt.date >= start_date)
                        & (filtered["timestamp"].dt.date <= end_date)
                    ]

            if selected_type != "All":
                filtered = filtered[
                    filtered["analysis_type"] == selected_type.lower()
                ]

            if filtered.empty:
                st.warning("No analyses match the selected filters.")
            else:

                total_analyses = len(filtered)
                total_detections = int(
                    filtered["total_detections"].sum()
                )
                total_trash = int(
                    filtered["trash_detections"].sum()
                )
                total_other = int(
                    filtered["other_detections"].sum()
                )

                st.subheader("Analysis overview")

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Analyses", total_analyses)
                c2.metric("Total detections", total_detections)
                c3.metric("Trash detections", total_trash)
                c4.metric("Other detections", total_other)

                st.caption(
                    "These totals represent recorded detections across "
                    "analyses. They are not counts of unique physical objects."
                )

                st.divider()

                st.subheader("Analysis activity over time")

                activity = (
                    filtered.assign(
                        date=filtered["timestamp"].dt.date
                    )
                    .groupby("date", as_index=False)
                    .agg(analyses=("id", "count"))
                )

                activity["date"] = pd.to_datetime(activity["date"])

                fig_analyses = px.line(
                    activity,
                    x="date",
                    y="analyses",
                    markers=True,
                    title="Number of analyses recorded per day",
                    labels={
                        "date": "Date",
                        "analyses": "Number of analyses"
                    }
                )

                fig_analyses.update_xaxes(
                    tickformat="%d %b %Y",
                    title="Date"
                )
                fig_analyses.update_yaxes(
                    title="Analyses"
                )

                st.plotly_chart(
                    fig_analyses,
                    use_container_width=True
                )

                st.subheader("Detection counts over time")

                detection_activity = (
                    filtered.assign(
                        date=filtered["timestamp"].dt.date
                    )
                    .groupby("date", as_index=False)
                    .agg(
                        detections=("total_detections", "sum"),
                        trash=("trash_detections", "sum"),
                        other=("other_detections", "sum")
                    )
                )

                detection_activity["date"] = pd.to_datetime(
                    detection_activity["date"]
                )

                fig_detections = px.line(
                    detection_activity,
                    x="date",
                    y=["detections", "trash", "other"],
                    markers=True,
                    title="Recorded model detections per day",
                    labels={
                        "date": "Date",
                        "value": "Detection count",
                        "variable": "Detection type"
                    }
                )

                fig_detections.update_xaxes(
                    tickformat="%d %b %Y",
                    title="Date"
                )
                fig_detections.update_yaxes(
                    title="Detections"
                )

                st.plotly_chart(
                    fig_detections,
                    use_container_width=True
                )

                st.divider()

                left_chart, right_chart = st.columns(2)

                class_counts = Counter()

                for counts in filtered["class_counts"]:
                    if isinstance(counts, dict):
                        class_counts.update(counts)

                with left_chart:
                    st.subheader("Object class distribution")

                    if class_counts:
                        class_df = pd.DataFrame(
                            list(class_counts.items()),
                            columns=["Class", "Detections"]
                        )

                        class_df["Class"] = (
                            class_df["Class"]
                            .astype(str)
                            .str.replace("_", " ", regex=False)
                            .str.title()
                        )

                        class_df = class_df.sort_values(
                            "Detections",
                            ascending=True
                        )

                        fig_classes = px.bar(
                            class_df,
                            x="Detections",
                            y="Class",
                            orientation="h",
                            text="Detections",
                            title="Detections by object class",
                            labels={
                                "Class": "Object class",
                                "Detections": "Detection count"
                            }
                        )

                        fig_classes.update_traces(
                            textposition="outside"
                        )
                        fig_classes.update_layout(
                            yaxis_title="Object class",
                            xaxis_title="Detection count"
                        )

                        st.plotly_chart(
                            fig_classes,
                            use_container_width=True
                        )
                    else:
                        st.info("No class breakdown is available.")

                screening_counts = Counter()

                for screening in filtered["pollution_screening"]:
                    if isinstance(screening, dict):
                        level = screening.get("level")
                        if level:
                            screening_counts[level] += 1
                    elif isinstance(screening, str) and screening:
                        screening_counts[screening] += 1

                with right_chart:
                    st.subheader("Screening distribution")

                    if screening_counts:
                        screening_df = pd.DataFrame(
                            list(screening_counts.items()),
                            columns=["Screening", "Analyses"]
                        )

                        fig_screening = px.pie(
                            screening_df,
                            names="Screening",
                            values="Analyses",
                            title="Recorded screening indicators"
                        )

                        st.plotly_chart(
                            fig_screening,
                            use_container_width=True
                        )
                    else:
                        st.info("No screening information is available.")

                st.divider()

                st.subheader("Image and video analysis comparison")

                comparison_df = (
                    filtered.groupby("analysis_type", as_index=False)
                    .agg(
                        analyses=("id", "count"),
                        detections=("total_detections", "sum"),
                        trash=("trash_detections", "sum"),
                        other=("other_detections", "sum")
                    )
                )

                if not comparison_df.empty:
                    comparison_long = comparison_df.melt(
                        id_vars=["analysis_type"],
                        value_vars=[
                            "analyses",
                            "detections",
                            "trash",
                            "other"
                        ],
                        var_name="Metric",
                        value_name="Count"
                    )

                    comparison_long["analysis_type"] = (
                        comparison_long["analysis_type"]
                        .str.title()
                    )

                    fig_comparison = px.bar(
                        comparison_long,
                        x="analysis_type",
                        y="Count",
                        color="Metric",
                        barmode="group",
                        title="Recorded results by analysis type",
                        labels={
                            "analysis_type": "Analysis type",
                            "Count": "Recorded count"
                        }
                    )

                    st.plotly_chart(
                        fig_comparison,
                        use_container_width=True
                    )

                st.divider()

                st.subheader("Analysis insights")

                image_count = int(
                    (filtered["analysis_type"] == "image").sum()
                )
                video_count = int(
                    (filtered["analysis_type"] == "video").sum()
                )

                st.write(
                    f"- **{image_count}** image analyses and "
                    f"**{video_count}** video analyses are recorded "
                    "in this filtered view."
                )

                st.write(
                    f"- **{total_trash}** trash detections and "
                    f"**{total_other}** other detections were recorded."
                )

                if class_counts:
                    top_class, top_count = class_counts.most_common(1)[0]
                    st.write(
                        f"- The most frequently recorded class is "
                        f"**{top_class}** ({top_count} detections)."
                    )

                if screening_counts:
                    common_screening, screening_total = (
                        screening_counts.most_common(1)[0]
                    )
                    st.write(
                        f"- The most frequent screening indicator is "
                        f"**{common_screening}**, appearing in "
                        f"{screening_total} analyses."
                    )

                st.caption(
                    "Insights describe recorded application results only. "
                    "Screening indicators are heuristic and are not "
                    "scientifically validated pollution measurements."
                )

                st.divider()

                st.subheader("Recorded analysis data")

                display_df = filtered.copy()
                display_df["timestamp"] = (
                    display_df["timestamp"].astype(str)
                )

                st.dataframe(
                    display_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "Download filtered analytics CSV",
                    data=filtered.to_csv(index=False).encode("utf-8"),
                    file_name="oceaneye_filtered_analytics.csv",
                    mime="text/csv",
                    key="analytics_filtered_csv"
                )

        st.divider()

        st.subheader("Manage analytics records")

        if st.button(
            "Clear all analytics records",
            key="analytics_clear_button"
        ):
            st.session_state.confirm_clear_analytics = True

        if st.session_state.get("confirm_clear_analytics", False):

            st.warning(
                "This permanently deletes all analytics records. "
                "Analysis History and Mapping records are not deleted."
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:
                if st.button(
                    "Confirm deletion",
                    key="confirm_analytics_clear",
                    type="primary"
                ):
                    st.session_state.analytics.clear_history()
                    st.session_state.confirm_clear_analytics = False
                    st.success("Analytics records cleared.")
                    st.rerun()

            with cancel_col:
                if st.button(
                    "Cancel",
                    key="cancel_analytics_clear"
                ):
                    st.session_state.confirm_clear_analytics = False
                    st.rerun()


# GEOGRAPHICAL MAPPING
# ---------------------------------------------------------


elif page == "Geographical Mapping":

    import plotly.express as px
    
    st.header("🌍 Geographical Pollution Mapping")

    st.write(
        "Record the geographical locations associated with your "
        "marine trash analyses. Locations must be supplied or verified "
        "by the user."
    )

    # ---------------------------------------------------------

    # ---------------------------------------------------------
    # LOCATION INPUT METHODS
    # ---------------------------------------------------------

    st.subheader("Choose how to provide a location")

    # PLACE SEARCH
    with st.expander("🔎 Search for a place", expanded=True):

        place_query = st.text_input(
            "Enter a place, beach, city or observation site",
            key="mapping_place_query"
        )

        if st.button("Search place", key="mapping_place_search"):

            if not place_query.strip():
                st.warning("Enter a place name first.")

            else:
                try:
                    from geopy.geocoders import Nominatim

                    geocoder = Nominatim(
                        user_agent="OceanEyeAI_MarineMapping"
                    )

                    result = geocoder.geocode(
                        place_query.strip(),
                        timeout=10
                    )

                    if result:

                        st.session_state["mapping_latitude"] = float(
                            result.latitude
                        )

                        st.session_state["mapping_longitude"] = float(
                            result.longitude
                        )

                        st.session_state["mapping_place_name"] = (
                            result.address
                        )

                        st.success(
                            f"Place found: {result.address}"
                        )

                        st.rerun()

                    else:
                        st.warning(
                            "No matching place found. Try a more specific name."
                        )

                except Exception as error:
                    st.error(f"Place search failed: {error}")

    # DEVICE GPS
    with st.expander("📡 Use device GPS"):

        st.write(
            "Allow your browser to access your device location when prompted."
        )

        try:
            from streamlit_geolocation import streamlit_geolocation

            # This installed package version accepts no arguments.
            gps_data = streamlit_geolocation()
            st.write("GPS component output:", gps_data)

            if gps_data and gps_data.get("latitude") is not None:

                gps_latitude = gps_data.get("latitude")
                gps_longitude = gps_data.get("longitude")

                st.write(f"Latitude: {gps_latitude}")
                st.write(f"Longitude: {gps_longitude}")

                if st.button(
                    "Use this GPS location",
                    key="mapping_use_gps"
                ):

                    st.session_state["mapping_latitude"] = float(
                        gps_latitude
                    )

                    st.session_state["mapping_longitude"] = float(
                        gps_longitude
                    )

                    st.session_state["mapping_place_name"] = (
                        "Device GPS location"
                    )

                    st.success("GPS coordinates selected.")
                    st.rerun()

            else:
                st.info(
                    "Waiting for location permission or GPS coordinates. "
                    "Check your browser's location permission."
                )

        except Exception as error:
            st.warning(f"Device GPS is unavailable: {error}")

    # MAP POINT SELECTION
    with st.expander("🗺️ Select a point on the map"):

        st.write(
            "Click the map to select a coordinate. "
            "The coordinates will be transferred to the location form."
        )

        try:
            import folium
            from streamlit_folium import st_folium

            saved_points = st.session_state.mapping.get_locations()

            if saved_points:
                center_lat = sum(
                    float(item["latitude"]) for item in saved_points
                ) / len(saved_points)

                center_lon = sum(
                    float(item["longitude"]) for item in saved_points
                ) / len(saved_points)

                zoom_level = 5
            else:
                center_lat, center_lon = 0, 0
                zoom_level = 2

            selection_map = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=zoom_level
            )

            selected_map_point = st_folium(
                selection_map,
                height=400,
                use_container_width=True,
                key="oceaneye_location_picker",
                returned_objects=["last_clicked"]
            )

            if selected_map_point and selected_map_point.get("last_clicked"):

                clicked = selected_map_point["last_clicked"]

                clicked_lat = float(clicked["lat"])
                clicked_lon = float(clicked["lng"])

                click_signature = (
                    f"{clicked_lat:.7f},{clicked_lon:.7f}"
                )

                if (
                    st.session_state.get(
                        "mapping_last_click_signature"
                    ) != click_signature
                ):
                    st.session_state["mapping_last_click_signature"] = (
                        click_signature
                    )
                    st.session_state["mapping_latitude"] = clicked_lat
                    st.session_state["mapping_longitude"] = clicked_lon
                    st.session_state["mapping_place_name"] = (
                        "Map-selected location"
                    )
                    st.session_state["mapping_location_selected"] = True
                    st.rerun()

            if st.session_state.get("mapping_location_selected"):
                st.success(
                    "Selected coordinates: "
                    f"{st.session_state['mapping_latitude']:.6f}, "
                    f"{st.session_state['mapping_longitude']:.6f}"
                )

        except Exception as error:
            st.error(f"Map point selection unavailable: {error}")

    st.caption(
        "Place search requires an internet connection. GPS requires "
        "browser permission and a supported device. Map coordinates "
        "must be explicitly selected by the user."
    )

    # ADD LOCATION
    # ---------------------------------------------------------

    st.subheader("📍 Add a location")

    # Initialize widget state before creating the widgets.
    st.session_state.setdefault("mapping_latitude", 0.0)
    st.session_state.setdefault("mapping_longitude", 0.0)
    st.session_state.setdefault("mapping_place_name", "")

    with st.form("location_form"):

        location_name = st.text_input(
            "Location name",
            value=st.session_state.get("mapping_place_name", ""),
            placeholder="e.g. Observation Site A"
        )

        col1, col2 = st.columns(2)

        with col1:
            latitude = st.number_input(
                "Latitude",
                min_value=-90.0,
                max_value=90.0,
                format="%.6f",
                key="mapping_latitude"
            )

        with col2:
            longitude = st.number_input(
                "Longitude",
                min_value=-180.0,
                max_value=180.0,
                format="%.6f",
                key="mapping_longitude"
            )

        col3, col4 = st.columns(2)

        with col3:
            analysis_type = st.selectbox(
                "Analysis type",
                ["image", "video"]
            )

        with col4:
            trash_count = st.number_input(
                "Trash detections",
                min_value=0,
                step=1
            )

        screening_level = st.selectbox(
            "Screening level",
            ["No trash detected", "Low", "Moderate", "High"]
        )

        description = st.text_area(
            "Observation description",
            placeholder="Optional notes about this location..."
        )

        location_verified = st.checkbox(
            "I have checked that these coordinates are correct."
        )

        submitted = st.form_submit_button("Save location")

        if submitted:

            if not location_name.strip():
                st.warning("Please enter a location name.")

            elif not location_verified:
                st.warning(
                    "Please confirm that you have checked the coordinates."
                )

            else:
                try:
                    st.session_state.mapping.add_location(
                        latitude=latitude,
                        longitude=longitude,
                        analysis_type=analysis_type,
                        trash_detections=int(trash_count),
                        location_name=location_name.strip(),
                        description=description,
                        screening_level=screening_level
                    )

                    st.session_state["mapping_location_selected"] = True
                    st.success("Location saved successfully.")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not save location: {error}")

    st.divider()


    # LOAD LOCATIONS
    # ---------------------------------------------------------

    locations = st.session_state.mapping.get_locations()

    if not locations:

        st.info(
            "No locations have been recorded yet. "
            "Add a verified location to begin geographical analysis."
        )

    else:

        df = pd.DataFrame(locations)

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        )

        df = df.dropna(subset=["timestamp"])

        # -----------------------------------------------------
        # FILTERS
        # -----------------------------------------------------

        st.subheader("🔎 Filter recorded locations")

        col1, col2, col3 = st.columns(3)

        with col1:
            type_filter = st.selectbox(
                "Analysis type",
                ["All", "Image", "Video"],
                key="mapping_type_filter"
            )

        with col2:
            screening_filter = st.selectbox(
                "Screening level",
                ["All", "No trash detected", "Low", "Moderate", "High"],
                key="mapping_screening_filter"
            )

        with col3:
            min_date = df["timestamp"].min().date()
            max_date = df["timestamp"].max().date()

            date_range = st.date_input(
                "Date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="mapping_date_filter"
            )

        start_date = None
        end_date = None

        if isinstance(date_range, (tuple, list)):
            if len(date_range) == 2:
                start_date, end_date = date_range

        filtered_locations = st.session_state.mapping.get_filtered_locations(
            analysis_type=type_filter,
            screening_level=screening_filter,
            start_date=start_date,
            end_date=end_date
        )

        filtered_df = pd.DataFrame(filtered_locations)

        if not filtered_locations:

            st.warning("No locations match the selected filters.")

        else:

            # -------------------------------------------------
            # SUMMARY METRICS
            # -------------------------------------------------

            st.subheader("📊 Location summary")

            total_locations = len(filtered_locations)

            total_trash = sum(
                item["trash_detections"]
                for item in filtered_locations
            )

            image_locations = sum(
                item["analysis_type"] == "image"
                for item in filtered_locations
            )

            video_locations = sum(
                item["analysis_type"] == "video"
                for item in filtered_locations
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Recorded locations", total_locations)
            col2.metric("Trash detections", total_trash)
            col3.metric("Image analyses", image_locations)
            col4.metric("Video analyses", video_locations)

            st.caption(
                "Detection totals represent recorded model predictions, "
                "not verified quantities of physical waste."
            )

            # -------------------------------------------------
            # MAP VISUALIZATION
            # -------------------------------------------------

            st.subheader("🗺️ Geographical distribution")

            map_df = filtered_df.rename(
                columns={
                    "latitude": "latitude",
                    "longitude": "longitude"
                }
            )

            map_df["latitude"] = pd.to_numeric(
                map_df["latitude"], errors="coerce"
            )

            map_df["longitude"] = pd.to_numeric(
                map_df["longitude"], errors="coerce"
            )

            map_df = map_df.dropna(
                subset=["latitude", "longitude"]
            )

            if not map_df.empty:

                tab1, tab2 = st.tabs([
                    "Location map",
                    "Detection concentration"
                ])

                with tab1:

                    st.map(
                        map_df[["latitude", "longitude"]],
                        use_container_width=True
                    )

                    st.caption(
                        "Each point represents a user-recorded observation."
                    )

                with tab2:

                    if len(map_df) >= 2:

                        try:
                            density_fig = px.density_mapbox(
                                map_df,
                                lat="latitude",
                                lon="longitude",
                                z="trash_detections",
                                radius=25,
                                zoom=1,
                                mapbox_style="open-street-map",
                                hover_name="location_name",
                                hover_data=[
                                    "trash_detections",
                                    "analysis_type",
                                    "screening_level"
                                ],
                                title="Recorded detection concentration"
                            )

                            density_fig.update_layout(
                                margin=dict(l=0, r=0, t=45, b=0),
                                height=500
                            )

                            st.plotly_chart(
                                density_fig,
                                use_container_width=True
                            )

                        except Exception as error:
                            st.warning(
                                f"Density visualization unavailable: {error}"
                            )

                    else:
                        st.info(
                            "At least two recorded locations are needed "
                            "for a useful concentration visualization."
                        )

                    st.caption(
                        "Concentration represents recorded detections. "
                        "It is not a scientifically verified pollution "
                        "hotspot or environmental measurement."
                    )

            else:
                st.warning("No valid coordinates are available.")

            # -------------------------------------------------
            # LOCATION TABLE
            # -------------------------------------------------

            st.subheader("📋 Recorded locations")

            display_columns = [
                "id",
                "location_name",
                "latitude",
                "longitude",
                "analysis_type",
                "trash_detections",
                "screening_level",
                "timestamp",
                "description"
            ]

            st.dataframe(
                filtered_df[
                    [
                        column for column in display_columns
                        if column in filtered_df.columns
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        # -----------------------------------------------------
        # EDIT AND DELETE
        # -----------------------------------------------------

        st.subheader("✏️ Manage saved locations")

        location_options = {
            f'{item["id"]} — {item["location_name"] or "Unnamed location"}': item["id"]
            for item in locations
        }

        selected_label = st.selectbox(
            "Select a location",
            list(location_options.keys()),
            key="mapping_manage_location"
        )

        selected_id = location_options[selected_label]

        selected_location = st.session_state.mapping.get_location(
            selected_id
        )

        if selected_location:

            with st.expander("Edit selected location"):

                with st.form("edit_location_form"):

                    edit_name = st.text_input(
                        "Location name",
                        value=selected_location["location_name"] or ""
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        edit_latitude = st.number_input(
                            "Latitude",
                            min_value=-90.0,
                            max_value=90.0,
                            value=float(selected_location["latitude"]),
                            format="%.6f"
                        )

                    with col2:
                        edit_longitude = st.number_input(
                            "Longitude",
                            min_value=-180.0,
                            max_value=180.0,
                            value=float(selected_location["longitude"]),
                            format="%.6f"
                        )

                    edit_type = st.selectbox(
                        "Analysis type",
                        ["image", "video"],
                        index=(
                            0 if selected_location["analysis_type"] == "image"
                            else 1
                        )
                    )

                    edit_count = st.number_input(
                        "Trash detections",
                        min_value=0,
                        step=1,
                        value=int(selected_location["trash_detections"])
                    )

                    screening_options = [
                        "No trash detected", "Low", "Moderate", "High"
                    ]

                    old_screening = selected_location.get(
                        "screening_level", ""
                    )

                    edit_screening = st.selectbox(
                        "Screening level",
                        screening_options,
                        index=(
                            screening_options.index(old_screening)
                            if old_screening in screening_options
                            else 0
                        )
                    )

                    edit_description = st.text_area(
                        "Description",
                        value=selected_location.get("description", "") or ""
                    )

                    save_edit = st.form_submit_button("Save changes")

                    if save_edit:

                        try:
                            st.session_state.mapping.update_location(
                                selected_id,
                                location_name=edit_name,
                                latitude=edit_latitude,
                                longitude=edit_longitude,
                                analysis_type=edit_type,
                                trash_detections=edit_count,
                                screening_level=edit_screening,
                                description=edit_description
                            )

                            st.success("Location updated.")
                            st.rerun()

                        except Exception as error:
                            st.error(f"Update failed: {error}")

            with st.expander("Delete selected location"):

                confirm_delete = st.checkbox(
                    "I confirm that I want to delete this location.",
                    key=f"confirm_delete_location_{selected_id}"
                )

                if st.button(
                    "Delete location",
                    key=f"delete_location_{selected_id}"
                ):

                    if confirm_delete:

                        st.session_state.mapping.delete_location(
                            selected_id
                        )

                        st.success("Location deleted.")
                        st.rerun()

                    else:
                        st.warning(
                            "Please confirm before deleting this location."
                        )


    # ---------------------------------------------------------
    # IMAGE EXIF GPS EXTRACTION
    # ---------------------------------------------------------

    st.divider()
    st.subheader("📷 Extract GPS from an image")

    st.write(
        "Upload an image containing embedded GPS metadata. "
        "Some phones and cameras store the capture location in EXIF."
    )

    gps_image = st.file_uploader(
        "Upload an image to inspect its GPS metadata",
        type=["jpg", "jpeg", "tiff"],
        key="mapping_exif_uploader"
    )

    if gps_image is not None:

        if st.button(
            "Read image GPS metadata",
            key="mapping_read_exif"
        ):

            try:
                from PIL import Image
                from PIL.ExifTags import TAGS, GPSTAGS

                import io

                image = Image.open(
                    io.BytesIO(gps_image.getvalue())
                )

                exif = image.getexif()

                gps_info = {}

                try:
                    gps_info = exif.get_ifd(34853)
                except Exception:
                    gps_info = {}

                decoded_gps = {}

                for tag_id, value in gps_info.items():
                    tag_name = GPSTAGS.get(tag_id, tag_id)
                    decoded_gps[tag_name] = value

                def convert_dms(value):

                    degrees, minutes, seconds = value

                    def rational_to_float(number):
                        if hasattr(number, "numerator"):
                            return float(number)
                        return float(number)

                    return (
                        rational_to_float(degrees)
                        + rational_to_float(minutes) / 60
                        + rational_to_float(seconds) / 3600
                    )

                if (
                    "GPSLatitude" in decoded_gps
                    and "GPSLongitude" in decoded_gps
                    and "GPSLatitudeRef" in decoded_gps
                    and "GPSLongitudeRef" in decoded_gps
                ):

                    exif_lat = convert_dms(
                        decoded_gps["GPSLatitude"]
                    )

                    exif_lon = convert_dms(
                        decoded_gps["GPSLongitude"]
                    )

                    if decoded_gps["GPSLatitudeRef"] == "S":
                        exif_lat = -exif_lat

                    if decoded_gps["GPSLongitudeRef"] == "W":
                        exif_lon = -exif_lon

                    st.session_state["mapping_exif_latitude"] = exif_lat
                    st.session_state["mapping_exif_longitude"] = exif_lon

                    st.success("GPS metadata found!")

                    st.write(f"Latitude: {exif_lat:.6f}")
                    st.write(f"Longitude: {exif_lon:.6f}")

                    if st.button(
                        "Use image GPS coordinates",
                        key="mapping_use_exif_gps"
                    ):

                        st.session_state["mapping_latitude"] = exif_lat
                        st.session_state["mapping_longitude"] = exif_lon

                        st.session_state["mapping_place_name"] = (
                            "Image EXIF GPS location"
                        )

                        st.success(
                            "Image GPS coordinates transferred to the location form."
                        )

                        st.rerun()

                else:

                    st.warning(
                        "This image does not contain complete GPS metadata. "
                        "Try an original photo with location tagging enabled."
                    )

            except Exception as error:
                st.error(f"Could not read image metadata: {error}")


    st.caption(
        "Coordinates are user-supplied. OceanEye AI does not independently "
        "measure pollution, verify environmental conditions, or infer "
        "missing geographical coordinates."
    )


# AI ASSISTANT
# ---------------------------------------------------------


elif page == "AI Assistant":

    import os
    from modules.ocean_knowledge_base import (
        get_question_bank,
        search_questions
    )

    st.header("🤖 OceanEye AI Assistant")

    st.write(
        "Your interactive assistant for marine science, pollution, "
        "OceanEye AI and artificial intelligence."
    )



    # -----------------------------------------------------
    # ASSISTANT MODE
    # -----------------------------------------------------

    assistant_mode = st.radio(
        "Assistant mode",
        ["Offline assistant", "OpenAI API assistant"],
        horizontal=True,
        key="oceaneye_assistant_mode"
    )

    if "api_assistant" not in st.session_state:
        st.session_state.api_assistant = None

    if "api_assistant_key" not in st.session_state:
        st.session_state.api_assistant_key = None

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # -----------------------------------------------------
    # SEARCHABLE QUESTION BANK
    # -----------------------------------------------------

    question_bank = get_question_bank()

    st.caption(
        "The offline knowledge base contains 200 distinct questions "
        "across 10 educational categories."
    )

    st.divider()

    st.subheader("🔎 Explore suggested questions")

    search_question = st.text_input(
        "Search the question bank",
        placeholder="Search marine pollution, YOLO, precision...",
        key="assistant_question_search"
    )

    selected_category = st.selectbox(
        "Question category",
        ["All Categories"] + list(question_bank.keys()),
        key="assistant_question_category"
    )

    filtered_questions = search_questions(
        search_question,
        category=(
            None if selected_category == "All Categories"
            else selected_category
        )
    )

    if filtered_questions:

        selected_question = st.selectbox(
            "Choose a suggested question",
            ["Select a question..."] + filtered_questions,
            key="assistant_selected_question"
        )

        if st.button(
            "Use selected question",
            key="assistant_use_question"
        ):

            if selected_question != "Select a question...":

                st.session_state.assistant_question_input = (
                    selected_question
                )

                st.success(
                    "Question added to the chat input. "
                    "Press Send when you are ready."
                )

    else:
        st.info("No matching questions found.")

    st.divider()

    # -----------------------------------------------------
    # ANALYSIS CONTEXT
    # -----------------------------------------------------

    st.subheader("📊 Analysis context")

    image_result = st.session_state.get("image_result")
    video_result = st.session_state.get("video_result")

    available_contexts = []

    if image_result is not None:
        available_contexts.append("Latest image analysis")

    if video_result is not None:
        available_contexts.append("Latest video analysis")

    if available_contexts:

        selected_contexts = st.multiselect(
            "Include analysis information in your question",
            available_contexts,
            default=[],
            key="assistant_analysis_context_selection"
        )

    else:

        selected_contexts = []

        st.caption(
            "No image or video analysis is currently available. "
            "Run an analysis first to provide context."
        )

    analysis_context = {}

    if "Latest image analysis" in selected_contexts:

        analysis_context["image"] = {
            "total_detections": image_result.get("total_detections", 0),
            "trash_detections": image_result.get("trash_detections", 0),
            "other_detections": image_result.get("other_detections", 0),
            "class_counts": image_result.get("class_counts", {}),
            "pollution_screening": image_result.get(
                "pollution_screening"
            )
        }

    if "Latest video analysis" in selected_contexts:

        analysis_context["video"] = {
            "frames_processed": video_result.get("frames_processed", 0),
            "total_detections": video_result.get("total_detections", 0),
            "trash_detections": video_result.get("trash_detections", 0),
            "estimated_unique_trash": video_result.get(
                "estimated_unique_trash", 0
            ),
            "class_counts": video_result.get("class_counts", {})
        }

    # -----------------------------------------------------
    # OPENAI API CONFIGURATION
    # -----------------------------------------------------

    api_key = None

    if assistant_mode == "OpenAI API assistant":

        api_key = os.getenv("OPENAI_API_KEY")

        try:
            api_key = api_key or st.secrets.get("OPENAI_API_KEY")
        except Exception:
            pass

        if not api_key:

            st.warning(
                "No OpenAI API key is configured. "
                "You can continue using the Offline assistant."
            )

        elif st.session_state.api_assistant_key != api_key:

            try:

                st.session_state.api_assistant = OceanEyeAssistant(
                    api_key=api_key
                )

                st.session_state.api_assistant_key = api_key

            except Exception:

                st.session_state.api_assistant = None
                st.session_state.api_assistant_key = None

                st.error(
                    "The OpenAI assistant could not be initialized. "
                    "Please check the API configuration."
                )

    # -----------------------------------------------------
    # CHAT HISTORY
    # -----------------------------------------------------

    st.divider()

    st.subheader("💬 Conversation")

    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    # -----------------------------------------------------
    # CHAT INPUT
    # -----------------------------------------------------

    question = st.chat_input(
        "Ask OceanEye AI a question...",
        key="assistant_question_input"
    )

    if question:

        st.session_state.chat_messages.append({
            "role": "user",
            "content": question
        })

        try:

            if assistant_mode == "Offline assistant":

                assistant = st.session_state.offline_assistant

                answer = assistant.ask(
                    question,
                    analysis_context=analysis_context or None
                )

            elif api_key and st.session_state.api_assistant:

                assistant = st.session_state.api_assistant

                answer = assistant.ask(
                    question,
                    analysis_context=analysis_context or None
                )

            else:

                answer = (
                    "The OpenAI assistant is currently unavailable. "
                    "Please configure API access or switch to Offline mode."
                )

            st.session_state.chat_messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:

            error_text = str(error).lower()

            if (
                "insufficient_quota" in error_text
                or "credit_balance_exhausted" in error_text
                or "exceeded your current quota" in error_text
            ):

                friendly_message = (
                    "The OpenAI API account has exhausted its available "
                    "credits. The API assistant cannot respond until "
                    "credits are available. You can continue using "
                    "the Offline assistant."
                )

            elif "rate_limit" in error_text:

                friendly_message = (
                    "The API is temporarily rate-limited. "
                    "Please wait and try again, or use Offline mode."
                )

            elif (
                "authentication" in error_text
                or "api key" in error_text
                or "unauthorized" in error_text
            ):

                friendly_message = (
                    "The API key could not be authenticated. "
                    "Please check your configuration."
                )

            else:

                friendly_message = (
                    "The assistant encountered an unexpected error. "
                    "Please try again or use Offline mode."
                )

            st.session_state.chat_messages.append({
                "role": "assistant",
                "content": friendly_message
            })

        st.rerun()

    # -----------------------------------------------------
    # CLEAR CONVERSATION
    # -----------------------------------------------------

    if st.button(
        "🗑️ Clear conversation",
        key="assistant_clear_conversation"
    ):

        st.session_state.chat_messages = []

        st.session_state.offline_assistant.reset_conversation()

        if st.session_state.api_assistant:

            st.session_state.api_assistant.reset_conversation()

        st.rerun()


# ---------------------------------------------------------

# EXPLAINABILITY
# ---------------------------------------------------------

elif page == "Explainability":

    from modules.explainability import explain_detection

    st.header("🔍 Model Explainability")

    st.write(
        "Inspect individual image predictions or tracked objects in a video. "
        "Explanations describe observable model outputs, not the model's "
        "internal reasoning."
    )

    image_result = st.session_state.get("image_result")
    video_result = st.session_state.get("video_result")

    analysis_choice = st.radio(
        "Choose analysis to explain",
        ["Image", "Video"],
        horizontal=True,
        key="explainability_analysis_choice"
    )

    # --------------------------------------------------------
    # IMAGE EXPLAINABILITY
    # --------------------------------------------------------

    if analysis_choice == "Image":

        if image_result is None:
            st.info(
                "No image analysis is available. Run an image detection first."
            )

        else:
            image_explanations = explain_image_results(image_result)
            detections = image_explanations["detections"]

            st.subheader("📊 Image detection overview")

            c1, c2, c3 = st.columns(3)
            c1.metric(
                "Total predictions",
                image_explanations["total_detections"]
            )
            c2.metric(
                "Marine trash",
                image_explanations["trash_detections"]
            )
            c3.metric(
                "Other predictions",
                image_explanations["other_detections"]
            )

            st.info(image_explanations["summary"])

            if detections:
                values = [
                    item["confidence_percent"]
                    for item in detections
                ]

                high = sum(value >= 70 for value in values)
                medium = sum(30 <= value < 70 for value in values)
                low = sum(value < 30 for value in values)

                st.subheader("📈 Confidence distribution")

                c1, c2, c3 = st.columns(3)
                c1.metric("High confidence", high)
                c2.metric("Medium confidence", medium)
                c3.metric("Low confidence", low)

            st.divider()
            st.subheader("🖼️ Original and annotated image")

            original_image = image_result.get("original_image")
            annotated_image = image_result.get("annotated_image")

            image_col1, image_col2 = st.columns(2)

            with image_col1:
                st.markdown("**Original image**")
                if original_image is not None:
                    st.image(
                        original_image,
                        use_container_width=True
                    )
                else:
                    st.warning("Original image is unavailable.")

            with image_col2:
                st.markdown("**AI-annotated image**")
                if annotated_image is not None:
                    st.image(
                        annotated_image,
                        use_container_width=True
                    )
                else:
                    st.warning("Annotated image is unavailable.")

            st.divider()
            st.subheader("🔎 Explain one selected detection")

            if not detections:
                st.success(
                    "No objects were detected at the selected confidence threshold."
                )

            else:
                detection_labels = [
                    (
                        f"Detection {index + 1}: "
                        f"{item['detected_class']} "
                        f"({item['confidence']})"
                    )
                    for index, item in enumerate(detections)
                ]

                selected_label = st.selectbox(
                    "Select a detection",
                    detection_labels,
                    key="explainability_image_detection"
                )

                selected_index = detection_labels.index(selected_label)
                item = detections[selected_index]

                st.markdown(
                    f"**Predicted class:** {item['detected_class']}"
                )
                st.markdown(
                    f"**Category:** {item['class_group']}"
                )

                c1, c2 = st.columns(2)
                c1.metric("Model confidence", item["confidence"])
                c2.metric(
                    "Confidence category",
                    item["confidence_category"]
                )

                st.write(item["confidence_interpretation"])

                st.markdown("**What does this prediction mean?**")
                st.write(item["class_interpretation"])

                st.markdown("**📐 Bounding-box information**")

                if item["bounding_box"] is not None:
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Width", f"{item['box_width']} px")
                    c2.metric("Height", f"{item['box_height']} px")
                    c3.metric("Area", f"{item['box_area']} px²")

                    st.write(
                        "Coordinates (x1, y1, x2, y2):",
                        item["bounding_box"]
                    )
                    st.caption(item["position_interpretation"])

                    # Show the selected detection's image region.
                    if original_image is not None:
                        x1, y1, x2, y2 = item["bounding_box"]

                        left = max(0, int(x1))
                        top = max(0, int(y1))
                        right = min(original_image.width, int(x2))
                        bottom = min(original_image.height, int(y2))

                        if right > left and bottom > top:
                            st.markdown("**Selected detection region**")
                            st.image(
                                original_image.crop(
                                    (left, top, right, bottom)
                                ),
                                caption="Crop of the selected bounding-box region"
                            )
                else:
                    st.warning("Bounding-box coordinates unavailable.")

                st.caption(item["limitation"])

    # --------------------------------------------------------
    # VIDEO EXPLAINABILITY
    # --------------------------------------------------------

    else:

        if video_result is None:
            st.info(
                "No video analysis is available. Run a video detection first."
            )

        else:
            video_records = video_result.get("detection_records", [])

            st.subheader("📊 Video detection overview")

            c1, c2, c3 = st.columns(3)
            c1.metric(
                "Frames processed",
                video_result.get("frames_processed", 0)
            )
            c2.metric(
                "Frame detections",
                video_result.get("total_detections", 0)
            )
            c3.metric(
                "Estimated unique trash",
                video_result.get("estimated_unique_trash", 0)
            )

            st.caption(
                "Frame detections count predictions across processed frames. "
                "They are not the same as unique physical objects."
            )

            if not video_records:
                st.info(
                    "No detailed video detection records are available "
                    "for this analysis."
                )

            else:
                confidence_values = [
                    float(record.get("confidence_percent", 0))
                    for record in video_records
                ]

                high = sum(value >= 70 for value in confidence_values)
                medium = sum(30 <= value < 70 for value in confidence_values)
                low = sum(value < 30 for value in confidence_values)

                st.subheader("📈 Video confidence distribution")

                c1, c2, c3 = st.columns(3)
                c1.metric("High confidence", high)
                c2.metric("Medium confidence", medium)
                c3.metric("Low confidence", low)

                tracked_records = [
                    record for record in video_records
                    if record.get("track_id") is not None
                ]

                untracked_records = [
                    record for record in video_records
                    if record.get("track_id") is None
                ]

                st.divider()
                st.subheader("🎯 Select a tracked object")

                if tracked_records:

                    track_groups = {}

                    for record in tracked_records:
                        key = (
                            record.get("class_name", "Unknown"),
                            record.get("track_id")
                        )
                        track_groups.setdefault(key, []).append(record)

                    track_keys = sorted(
                        track_groups.keys(),
                        key=lambda value: (
                            str(value[0]),
                            int(value[1])
                        )
                    )

                    track_labels = [
                        (
                            f"Track ID {track_id} — {class_name} "
                            f"({len(track_groups[(class_name, track_id)])} "
                            f"frame detections)"
                        )
                        for class_name, track_id in track_keys
                    ]

                    selected_track_label = st.selectbox(
                        "Choose a tracked object",
                        track_labels,
                        key="explainability_video_track"
                    )

                    selected_track_index = track_labels.index(
                        selected_track_label
                    )

                    selected_class, selected_track_id = track_keys[
                        selected_track_index
                    ]

                    selected_records = track_groups[
                        (selected_class, selected_track_id)
                    ]

                    st.markdown(
                        f"**Selected object:** {selected_class}"
                    )
                    st.markdown(
                        f"**Tracking ID:** {selected_track_id}"
                    )

                    st.write(
                        f"Recorded in {len(selected_records)} "
                        "processed frame(s)."
                    )

                    st.markdown("**Observations across frames**")

                    for record in selected_records:
                        explanation = explain_detection({
                            "class_name": record.get(
                                "class_name", "Unknown"
                            ),
                            "confidence_percent": record.get(
                                "confidence_percent", 0
                            ),
                            "box": record.get("bounding_box")
                        })

                        with st.expander(
                            (
                                f"Frame {record.get('frame_number', '?')} — "
                                f"{record.get('timestamp_seconds', 0)} s"
                            )
                        ):
                            c1, c2 = st.columns(2)
                            c1.metric(
                                "Confidence",
                                explanation["confidence"]
                            )
                            c2.metric(
                                "Confidence category",
                                explanation["confidence_category"]
                            )

                            st.write(
                                explanation["confidence_interpretation"]
                            )
                            st.write(
                                explanation["class_interpretation"]
                            )

                            if explanation["bounding_box"] is not None:
                                st.write(
                                    "Bounding box:",
                                    explanation["bounding_box"]
                                )
                            else:
                                st.warning(
                                    "Bounding-box coordinates unavailable."
                                )

                            st.caption(explanation["limitation"])

                else:
                    st.info(
                        "No tracking IDs were recorded for this video. "
                        "Individual tracked-object explanations are unavailable."
                    )

                # ------------------------------------------------
                # DETECTIONS WITHOUT TRACKING IDS
                # ------------------------------------------------

                st.divider()
                st.subheader("⚠️ Detections without tracking IDs")

                st.write(
                    f"Untracked frame detections: {len(untracked_records)}"
                )

                if untracked_records:
                    st.caption(
                        "These detections could not be linked to a persistent "
                        "tracking ID. They are shown as individual frame "
                        "observations and are not treated as unique objects."
                    )

                    untracked_options = [
                        (
                            f"Frame {record.get('frame_number', '?')} — "
                            f"{record.get('class_name', 'Unknown')} — "
                            f"{record.get('confidence_percent', 0)}%"
                        )
                        for record in untracked_records
                    ]

                    selected_untracked = st.selectbox(
                        "Select an untracked frame detection",
                        untracked_options,
                        key="explainability_untracked_detection"
                    )

                    untracked_index = untracked_options.index(
                        selected_untracked
                    )
                    record = untracked_records[untracked_index]

                    explanation = explain_detection({
                        "class_name": record.get(
                            "class_name", "Unknown"
                        ),
                        "confidence_percent": record.get(
                            "confidence_percent", 0
                        ),
                        "box": record.get("bounding_box")
                    })

                    c1, c2 = st.columns(2)
                    c1.metric("Predicted class", explanation["detected_class"])
                    c2.metric("Confidence", explanation["confidence"])

                    st.write(explanation["class_interpretation"])
                    st.write(explanation["confidence_interpretation"])
                    st.write(
                        "Frame:",
                        record.get("frame_number", "Unavailable")
                    )
                    st.write(
                        "Timestamp:",
                        record.get("timestamp_seconds", "Unavailable"),
                        "seconds"
                    )

                    if explanation["bounding_box"] is not None:
                        st.write(
                            "Bounding box:",
                            explanation["bounding_box"]
                        )

                    st.caption(explanation["limitation"])

                else:
                    st.success(
                        "All recorded frame detections have tracking IDs."
                    )

                st.divider()
                st.subheader("Video detection record")

                summary_rows = []

                for record in video_records:
                    summary_rows.append({
                        "Frame": record.get("frame_number"),
                        "Timestamp (s)": record.get("timestamp_seconds"),
                        "Class": record.get("class_name"),
                        "Confidence (%)": record.get("confidence_percent"),
                        "Tracking ID": record.get("track_id"),
                        "Bounding box": record.get("bounding_box")
                    })

                st.dataframe(
                    pd.DataFrame(summary_rows),
                    use_container_width=True,
                    hide_index=True
                )

    # --------------------------------------------------------
    # SCIENTIFIC AND MODEL LIMITATIONS
    # --------------------------------------------------------

    st.divider()
    st.subheader("⚠️ Understanding Model Limitations")

    st.markdown(
        """
        - **Confidence is not accuracy:** A high score does not guarantee
          a correct prediction.
        - **False positives:** Non-trash objects may be classified as trash.
        - **False negatives:** Actual marine trash may go undetected.
        - **Class limitations:** The model does not identify every
          specific plastic type.
        - **Tracking limitations:** Tracking IDs may be missing or may
          change when objects disappear or become obscured.
        - **Human verification:** Predictions should be reviewed before
          drawing environmental conclusions.
        """
    )

    st.warning(
        "These explanations describe model predictions only. They do not "
        "establish verified environmental pollution or reveal the model's "
        "internal reasoning. Human review is required."
    )

    st.caption(
        "This page does not implement Grad-CAM or claim to expose "
        "the neural network's internal reasoning."
    )


# SCIENTIFIC EVALUATION
# ---------------------------------------------------------


elif page == "Scientific Evaluation":

    import pandas as pd
    import plotly.graph_objects as go

    from modules.evaluation import (
        evaluate_predictions,
        evaluate_csv_rows
    )

    st.header("🧪 Scientific Model Evaluation")

    st.write(
        "Compare model predictions against human-verified "
        "ground-truth labels to evaluate detection performance."
    )

    st.warning(
        "Evaluation metrics are meaningful only when predictions "
        "are compared with independently verified ground-truth labels."
    )

    st.markdown("### 1. Choose evaluation input")

    input_method = st.radio(
        "Evaluation method",
        ["Manual Entry", "Upload CSV"],
        horizontal=True,
        key="evaluation_input_method"
    )

    result = None

    if input_method == "Manual Entry":

        st.markdown("#### Enter corresponding labels")

        st.caption(
            "Each ground-truth label must correspond to the "
            "prediction at the same position."
        )

        ground_truth_text = st.text_area(
            "Ground-truth labels",
            placeholder="trash, non-trash, trash, non-trash",
            key="evaluation_ground_truth"
        )

        predictions_text = st.text_area(
            "Model prediction labels",
            placeholder="trash, trash, trash, non-trash",
            key="evaluation_predictions"
        )

        if st.button(
            "Evaluate predictions",
            key="evaluate_manual_predictions"
        ):

            try:

                ground_truth = [
                    value.strip()
                    for value in ground_truth_text.split(",")
                    if value.strip()
                ]

                predictions = [
                    value.strip()
                    for value in predictions_text.split(",")
                    if value.strip()
                ]

                result = evaluate_predictions(
                    ground_truth,
                    predictions
                )

                st.session_state.evaluation_result = result
                st.session_state.evaluation_source = "Manual Entry"

                st.success("Evaluation completed successfully.")

            except Exception as error:
                st.error(f"Evaluation could not be completed: {error}")

    else:

        st.markdown("#### Upload labelled CSV")

        st.caption(
            "Required columns: ground_truth, prediction. "
            "Optional columns such as sample_id are retained in your file "
            "but are not used to calculate the metrics."
        )

        uploaded_csv = st.file_uploader(
            "Upload evaluation CSV",
            type=["csv"],
            key="evaluation_csv_upload"
        )

        if uploaded_csv is not None:

            try:

                evaluation_data = pd.read_csv(uploaded_csv)

                st.write("CSV preview")
                st.dataframe(
                    evaluation_data.head(10),
                    use_container_width=True
                )

                if st.button(
                    "Evaluate CSV",
                    key="evaluate_uploaded_csv"
                ):

                    result = evaluate_csv_rows(evaluation_data)

                    st.session_state.evaluation_result = result
                    st.session_state.evaluation_source = "CSV Upload"

                    st.success("CSV evaluation completed successfully.")

            except Exception as error:
                st.error(f"CSV evaluation could not be completed: {error}")

    result = st.session_state.get("evaluation_result")

    if result is not None:

        st.divider()

        st.markdown("### 2. Evaluation results")

        st.caption(
            "Input source: "
            + st.session_state.get("evaluation_source", "Unknown")
        )

        st.metric("Total evaluated samples", result["total_samples"])

        metric_columns = st.columns(5)

        metrics = [
            ("Accuracy", result["accuracy"]),
            ("Precision", result["precision"]),
            ("Recall", result["recall"]),
            ("F1-score", result["f1_score"]),
            ("Specificity", result["specificity"])
        ]

        for column, (label, value) in zip(metric_columns, metrics):

            column.metric(
                label,
                f"{value * 100:.2f}%"
            )

        st.markdown("### 3. Confusion matrix")

        matrix = result["confusion_matrix"]

        matrix_df = pd.DataFrame(
            matrix,
            index=["Actual Non-trash", "Actual Trash"],
            columns=["Predicted Non-trash", "Predicted Trash"]
        )

        st.dataframe(
            matrix_df,
            use_container_width=True
        )

        figure = go.Figure(
            data=go.Heatmap(
                z=matrix,
                x=["Predicted Non-trash", "Predicted Trash"],
                y=["Actual Non-trash", "Actual Trash"],
                text=matrix,
                texttemplate="%{text}",
                colorscale="Blues",
                showscale=True
            )
        )

        figure.update_layout(
            title="Confusion Matrix Visualization",
            xaxis_title="Predicted class",
            yaxis_title="Ground-truth class",
            height=400
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )

        st.markdown("### 4. Prediction breakdown")

        breakdown_columns = st.columns(4)

        breakdown = [
            ("True positives", result["true_positives"]),
            ("True negatives", result["true_negatives"]),
            ("False positives", result["false_positives"]),
            ("False negatives", result["false_negatives"])
        ]

        for column, (label, value) in zip(
            breakdown_columns,
            breakdown
        ):

            column.metric(label, value)

        st.markdown("### 5. Interpretation")

        st.write(
            f"- **Precision:** Of the samples predicted as trash, "
            f"{result['precision'] * 100:.2f}% were actually trash."
        )

        st.write(
            f"- **Recall:** The model identified "
            f"{result['recall'] * 100:.2f}% of the actual trash samples."
        )

        st.write(
            f"- **Specificity:** The model correctly identified "
            f"{result['specificity'] * 100:.2f}% of the non-trash samples."
        )

        st.write(
            f"- **F1-score:** The harmonic mean of precision and recall "
            f"was {result['f1_score'] * 100:.2f}%."
        )

        st.markdown("### 6. Scientific limitations")

        st.info(
            "These metrics describe only the samples supplied for this "
            "evaluation. They should not be interpreted as universal "
            "model performance or proof of real-world environmental accuracy."
        )

        st.write(
            "**About mAP:** Mean Average Precision is not calculated here. "
            "It requires suitable ground-truth bounding-box annotations "
            "and corresponding predicted boxes, not just image-level "
            "trash/non-trash labels."
        )

        st.caption(
            "Ground-truth labels should be independently verified. "
            "Evaluation results are only as reliable as the reference labels."
        )

    else:

        st.info(
            "Enter labelled samples or upload a CSV to begin evaluation."
        )


# ---------------------------------------------------------
# ANALYSIS HISTORY
# ---------------------------------------------------------

elif page == "Analysis History":

    import io
    import zipfile
    from modules.exports import generate_pdf_report, export_history_csv

    st.header("📚 Analysis History")
    st.caption("Search, filter, view and download your previous analyses.")

    records = st.session_state.history.get_history()

    if records:

        st.subheader("Analysis overview")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total analyses", len(records))
        col2.metric("Image analyses", sum(r.get("analysis_type") == "image" for r in records))
        col3.metric("Video analyses", sum(r.get("analysis_type") == "video" for r in records))

        st.divider()
        st.subheader("Search and filter")

        search_text = st.text_input(
            "Search by record ID, date or detected class",
            key="history_search"
        )

        type_filter = st.selectbox(
            "Analysis type",
            ["All", "Image", "Video"],
            key="history_type_filter"
        )

        filtered_records = []

        for record in records:
            if type_filter != "All" and record.get("analysis_type", "").lower() != type_filter.lower():
                continue

            searchable = " ".join([
                str(record.get("id", "")),
                str(record.get("timestamp", "")),
                str(record.get("analysis_type", "")),
                str(record.get("class_counts", "")),
                str(record.get("detections", "")),
                str(record.get("detection_records", ""))
            ]).lower()

            if search_text.lower() not in searchable:
                continue

            filtered_records.append(record)

        st.write(f"Matching records: **{len(filtered_records)}**")

        if filtered_records:

            st.dataframe(
                pd.DataFrame([
                    {
                        "Record ID": r.get("id"),
                        "Date": r.get("timestamp"),
                        "Type": r.get("analysis_type"),
                        "Total detections": r.get("total_detections", 0),
                        "Trash detections": r.get("trash_count", r.get("trash_detections", 0)),
                        "Other detections": r.get("other_count", r.get("other_detections", 0)),
                        "Detailed report": "Available" if r.get("report_data") else "Summary only"
                    }
                    for r in filtered_records
                ]),
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.subheader("Individual analysis")

            record_options = {
                f"Record #{r.get('id')} | {r.get('analysis_type', '').title()} | {r.get('timestamp', '')}": r.get("id")
                for r in filtered_records
            }

            selected_label = st.selectbox(
                "Select an analysis",
                list(record_options.keys()),
                key="history_record_selector"
            )

            selected_id = record_options[selected_label]
            selected_record = st.session_state.history.get_record(selected_id)

            if selected_record:

                with st.expander("View analysis details"):
                    st.json(selected_record)

                if selected_record.get("report_data"):
                    st.caption("Detailed detection information is available for this report.")
                else:
                    st.info(
                        "This is an older history record. Its summary is available, "
                        "but detailed detection snapshots were not stored."
                    )

                try:
                    pdf_data = generate_pdf_report(
                        selected_record,
                        analysis_type=selected_record.get("analysis_type", "image")
                    )

                    st.download_button(
                        "📄 Download individual PDF report",
                        data=pdf_data,
                        file_name=f"oceaneye_record_{selected_id}.pdf",
                        mime="application/pdf",
                        key=f"history_pdf_{selected_id}"
                    )

                except Exception as error:
                    st.error(f"PDF generation failed: {error}")

                if st.button(
                    "Delete this analysis",
                    key=f"delete_history_{selected_id}"
                ):
                    st.session_state.history.delete_record(selected_id)
                    st.success("Analysis record deleted.")
                    st.rerun()

            st.divider()
            st.subheader("Download reports")

            def create_history_zip(records_to_export, include_csv=True):
                memory_file = io.BytesIO()

                with zipfile.ZipFile(
                    memory_file,
                    mode="w",
                    compression=zipfile.ZIP_DEFLATED
                ) as archive:

                    for record in records_to_export:
                        record_id = record.get("id", "unknown")
                        analysis_type = record.get("analysis_type", "image")

                        try:
                            pdf = generate_pdf_report(
                                record,
                                analysis_type=analysis_type
                            )

                            archive.writestr(
                                f"record_{record_id}_{analysis_type}.pdf",
                                pdf
                            )

                        except Exception as error:
                            archive.writestr(
                                f"record_{record_id}_export_error.txt",
                                str(error)
                            )

                    if include_csv:
                        archive.writestr(
                            "analysis_history.csv",
                            export_history_csv(records_to_export)
                        )

                memory_file.seek(0)
                return memory_file.getvalue()

            zip_col1, zip_col2 = st.columns(2)

            with zip_col1:
                matching_zip = create_history_zip(filtered_records)

                st.download_button(
                    "📦 Download matching records (ZIP)",
                    data=matching_zip,
                    file_name="oceaneye_matching_reports.zip",
                    mime="application/zip",
                    key="history_matching_zip"
                )

            with zip_col2:
                all_zip = create_history_zip(records)

                st.download_button(
                    "📦 Download all history (ZIP)",
                    data=all_zip,
                    file_name="oceaneye_all_history_reports.zip",
                    mime="application/zip",
                    key="history_all_zip"
                )

            try:
                csv_data = export_history_csv(filtered_records)

                st.download_button(
                    "📊 Download filtered history CSV",
                    data=csv_data,
                    file_name="oceaneye_analysis_history.csv",
                    mime="text/csv",
                    key="history_csv_download"
                )

            except Exception as error:
                st.warning(f"CSV export unavailable: {error}")

        else:
            st.info("No records match your search or filter.")

        st.divider()
        st.subheader("Clear all analysis history")

        if st.button("Clear all history", key="clear_all_history"):
            st.session_state.confirm_clear_history = True

        if st.session_state.get("confirm_clear_history", False):

            st.warning("Are you sure? This permanently deletes all saved history.")

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:
                if st.button("Yes, delete all", key="confirm_delete_all_history"):
                    st.session_state.history.clear_history()
                    st.session_state.confirm_clear_history = False
                    st.success("All history records deleted.")
                    st.rerun()

            with cancel_col:
                if st.button("Cancel", key="cancel_delete_all_history"):
                    st.session_state.confirm_clear_history = False
                    st.rerun()

    else:
        st.info("No analysis records are available yet.")


elif page == "About":

    st.title("🌊 About OceanEye AI")

    st.write(
        """
        **OceanEye AI – AI-Powered Marine Trash Detection** is an academic
        prototype that explores the use of artificial intelligence and
        computer vision to identify marine trash in underwater images
        and videos.

        The project uses a pretrained marine-object detection model to
        support visual screening, analysis, reporting and exploration
        of marine pollution.
        """
    )

    st.divider()

    st.subheader("🎯 Project objectives")

    st.markdown(
        """
        - Explore AI-based marine trash detection.
        - Identify trash and other marine-related objects.
        - Support image and video analysis.
        - Present detection results through analytics and reports.
        - Explore geographical analysis using user-provided locations.
        - Encourage transparent and scientifically responsible
          interpretation of AI predictions.
        """
    )

    st.subheader("🧠 Detection model")

    st.write(
        """
        OceanEye AI uses the **FathomNet Trash Detector**, based on the
        YOLOv8x architecture. The model predicts object classes and
        confidence scores from uploaded visual data.
        """
    )

    st.markdown(
        """
        - **Model:** FathomNet Trash Detector
        - **Architecture:** YOLOv8x
        - **Model developers:** MBARI researchers
        - **Source organization:** FathomNet
        - **Model attribution license stated in project materials:** CC BY 4.0
        """
    )

    st.caption(
        "The model can identify trash and other marine-related categories. "
        "It does not identify every specific type of plastic or guarantee "
        "that every detected object is marine waste."
    )

    st.divider()

    st.subheader("⚙️ How the system works")

    st.markdown(
        """
        1. **Input:** The user uploads an image or video.
        2. **Model loading:** The detection model is loaded when analysis
           is requested.
        3. **Detection:** The model predicts objects and confidence scores.
        4. **Visualisation:** Detected objects are displayed with bounding
           boxes and labels.
        5. **Analysis:** Detection counts and screening indicators are
           calculated from the results.
        6. **Storage:** Analysis records can be reviewed in Analysis History.
        7. **Reporting:** Available results can be exported for further review.
        """
    )

    st.divider()

    st.subheader("🧩 Main project capabilities")

    with st.expander("🖼️ Image Detection"):
        st.write(
            "Analyze uploaded JPG, JPEG and PNG images. View annotated "
            "images, object labels, confidence scores, class counts and "
            "indicative pollution screening."
        )

    with st.expander("🎥 Video Detection"):
        st.write(
            "Analyze uploaded videos frame by frame, view processed video "
            "output, inspect detection statistics and estimate unique "
            "objects using ByteTrack tracking where available."
        )

    with st.expander("📊 Analytics Dashboard"):
        st.write(
            "Explore recorded analysis statistics, detection distributions "
            "and available history-based summaries."
        )

    with st.expander("🌍 Geographical Mapping"):
        st.write(
            "Explore analysis locations using coordinates or location "
            "information supplied by the user. The application does not "
            "invent geographical coordinates."
        )

    with st.expander("🤖 AI Assistant"):
        st.write(
            "Ask questions about marine pollution, conservation, detection "
            "concepts and OceanEye AI. An offline rule-based assistant is "
            "available, with optional OpenAI API support when configured."
        )

    with st.expander("🔍 Model Explainability"):
        st.write(
            "Inspect predicted object labels, bounding boxes and confidence "
            "values to understand the model's visible predictions."
        )

    with st.expander("🧪 Scientific Evaluation"):
        st.write(
            "Explore evaluation against supplied ground-truth labels. "
            "Metrics are meaningful only when verified reference "
            "annotations are available."
        )

    with st.expander("📚 Analysis History"):
        st.write(
            "Search, filter, inspect and manage previously recorded "
            "image and video analyses."
        )

    with st.expander("📄 Report Generation"):
        st.write(
            "Export available analysis information through PDF, CSV and "
            "ZIP downloads, including historical report exports."
        )

    st.divider()

    st.subheader("⚠️ Important scientific limitations")

    st.markdown(
        """
        - Model predictions may contain false positives and false negatives.
        - Detection confidence is not the same as scientific certainty.
        - Pollution screening levels are heuristic indicators, not validated
          environmental measurements.
        - Video tracking estimates object identity and may be imperfect.
        - Geographical analysis depends on the accuracy of user-provided
          location information.
        - AI-generated explanations should not be treated as proof of
          why a model made a prediction.
        - Reliable scientific evaluation requires verified labelled
          ground-truth data.
        - Results depend on image quality, visibility, model limitations
          and selected confidence thresholds.
        """
    )

    st.info(
        "OceanEye AI is an academic prototype for educational and "
        "exploratory purposes. It is not a substitute for professional "
        "environmental monitoring or scientific field assessment."
    )

    st.caption(
        "Model attribution: FathomNet Trash Detector | "
        "YOLOv8x | MBARI researchers | CC BY 4.0 "
        "(as stated in the project materials)."
    )

