
import cv2
import os
import tempfile
import torch
import subprocess
import shutil
import time

from collections import Counter
from config import model_config as config
from modules.confidence import classify_confidence


def convert_to_browser_mp4(input_path, output_path=None):
    """Convert a video to browser-compatible H.264 MP4."""

    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg:
        raise RuntimeError(
            "FFmpeg is unavailable. Install FFmpeg before video conversion."
        )

    if output_path is None:
        temp = tempfile.NamedTemporaryFile(
            suffix=".mp4", delete=False
        )
        output_path = temp.name
        temp.close()

    command = [
        ffmpeg,
        "-y",
        "-i", input_path,
        "-map", "0:v:0",
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        "-shortest",
        output_path
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0 or not os.path.exists(output_path):
        if os.path.exists(output_path):
            os.remove(output_path)

        raise RuntimeError(
            "H.264 conversion failed: " + result.stderr[-1500:]
        )

    if os.path.getsize(output_path) == 0:
        os.remove(output_path)
        raise RuntimeError("The converted video is empty.")

    return output_path


def process_video(
    model,
    video_path,
    confidence=None,
    frame_interval=1,
    detection_mode="Show All Predictions"
):

    start_time = time.time()

    if confidence is None:
        confidence = config.DEFAULT_CONFIDENCE

    if not os.path.exists(video_path):
        raise FileNotFoundError(video_path)

    if frame_interval not in [1, 3, 5, 10]:
        raise ValueError("Frame interval must be 1, 3, 5 or 10.")

    if detection_mode not in [
        "Show All Predictions",
        "Reduce Uncertain Predictions"
    ]:
        raise ValueError("Invalid detection mode.")

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError("Unable to open input video.")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if width <= 0 or height <= 0:
        cap.release()
        raise ValueError("The uploaded video has invalid dimensions.")

    duration = total_frames / fps if fps > 0 else 0

    temp = tempfile.NamedTemporaryFile(
        suffix=".mp4", delete=False
    )
    raw_output_path = temp.name
    temp.close()

    output_path = None

    writer = cv2.VideoWriter(
        raw_output_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():
        cap.release()
        writer.release()

        if os.path.exists(raw_output_path):
            os.remove(raw_output_path)

        raise RuntimeError("Unable to create the processed video.")

    frame_index = 0
    frames_processed = 0

    total_detections = 0
    trash_detections = 0
    detections_without_ids = 0

    tracked_objects = set()
    unique_trash_objects = set()

    class_counts = Counter()
    confidence_counts = Counter()
    removed_counts = Counter()
    detection_records = []

    device = 0 if torch.cuda.is_available() else "cpu"

    try:

        while True:

            success, frame = cap.read()

            if not success:
                break

            if frame_index % frame_interval == 0:

                results = model.track(
                    source=frame,
                    persist=True,
                    tracker="bytetrack.yaml",
                    conf=confidence,
                    max_det=config.MAX_DETECTIONS,
                    device=device,
                    verbose=False
                )

                result = results[0]
                frames_processed += 1

                if result.boxes is not None:

                    keep_indices = []

                    for index, box in enumerate(result.boxes):

                        class_id = int(box.cls[0].item())
                        class_name = result.names[class_id].lower()
                        score = float(box.conf[0].item())

                        if (
                            detection_mode == "Show All Predictions"
                            or class_name == config.PRIMARY_TRASH_CLASS.lower()
                            or score >= 0.45
                        ):
                            keep_indices.append(index)
                        else:
                            removed_counts[class_name] += 1

                    result.boxes = result.boxes[keep_indices]

                annotated = result.plot(
                    conf=True,
                    labels=True,
                    boxes=True
                )

                if result.boxes is not None:

                    for box in result.boxes:

                        class_id = int(box.cls[0].item())
                        class_name = result.names[class_id]
                        score = float(box.conf[0].item())

                        confidence_info = classify_confidence(score)

                        total_detections += 1
                        class_counts[class_name] += 1
                        confidence_counts[
                            confidence_info["category"]
                        ] += 1

                        is_trash = (
                            class_name.lower()
                            == config.PRIMARY_TRASH_CLASS.lower()
                        )

                        if is_trash:
                            trash_detections += 1

                        track_id = None

                        if box.id is not None:

                            track_id = int(box.id[0].item())
                            object_key = (class_name, track_id)

                            tracked_objects.add(object_key)

                            if is_trash:
                                unique_trash_objects.add(object_key)

                        else:
                            detections_without_ids += 1

                        coordinates = [
                            float(value)
                            for value in box.xyxy[0].tolist()
                        ]

                        detection_records.append({
                            "frame_number": frame_index + 1,
                            "timestamp_seconds": round(
                                frame_index / fps, 3
                            ),
                            "class_name": class_name,
                            "confidence": round(score, 4),
                            "confidence_percent": round(score * 100, 2),
                            "confidence_category": confidence_info["category"],
                            "track_id": track_id,
                            "is_trash": is_trash,
                            "bounding_box": coordinates
                        })

                writer.write(annotated)

            else:
                writer.write(frame)

            frame_index += 1

    except Exception:

        cap.release()
        writer.release()

        if os.path.exists(raw_output_path):
            os.remove(raw_output_path)

        raise

    finally:
        cap.release()
        writer.release()

    try:
        output_path = convert_to_browser_mp4(raw_output_path)

    finally:
        if os.path.exists(raw_output_path):
            os.remove(raw_output_path)

    processing_time = time.time() - start_time

    return {
        "output_video": output_path,
        "video_duration": round(duration, 2),
        "video_width": width,
        "video_height": height,
        "video_resolution": f"{width} x {height}",
        "video_fps": round(fps, 2),
        "processing_time": round(processing_time, 2),
        "output_codec": "H.264 (AVC)",
        "original_total_frames": total_frames,
        "frames_processed": frames_processed,
        "total_detections": total_detections,
        "trash_detections": trash_detections,
        "other_detections": total_detections - trash_detections,
        "estimated_unique_objects": len(tracked_objects),
        "estimated_unique_trash": len(unique_trash_objects),
        "detections_without_ids": detections_without_ids,
        "class_counts": dict(class_counts),
        "confidence_counts": dict(confidence_counts),
        "removed_counts": dict(removed_counts),
        "detection_records": detection_records,
        "confidence_threshold": confidence,
        "frame_interval": frame_interval,
        "detection_mode": detection_mode
    }


print("OceanEye AI video detection module loaded.")
