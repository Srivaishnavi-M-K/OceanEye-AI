# 🌊 OceanEye AI
### AI-Powered Marine Trash Detection and Video Analytics

OceanEye AI is a computer vision application designed to detect marine debris in underwater images and videos using a pretrained YOLOv8 deep learning model.

The application provides visual detection, video analytics, unique-object tracking, pollution screening and downloadable analysis reports.

## 🎯 Project Objectives

- Detect marine trash in underwater images and videos.
- Visualize detected objects using bounding boxes and confidence scores.
- Track unique objects across video frames.
- Generate useful detection analytics.
- Provide downloadable annotated results and PDF reports.

## ✨ Features

### 1. Image-Based Detection
- Upload underwater images.
- Detect marine trash and other supported marine classes.
- Display annotated images with bounding boxes.
- View detection counts and confidence scores.
- Download annotated images and PDF reports.

### 2. Video-Based Detection
- Upload underwater videos.
- Process selected video frames.
- Detect marine objects in sampled frames.
- Generate annotated video output.
- Download processed videos and PDF reports.

### 3. Unique Object Tracking
- Uses ByteTrack for object tracking across video frames.
- Assigns tracking IDs to detected objects.
- Estimates unique objects instead of simply counting repeated detections across frames.
- Displays unique trash-object analytics.

### 4. Video Analytics
- Frames processed.
- Frame-level detections.
- Class-wise detection breakdown.
- Estimated unique objects tracked.
- Estimated unique trash objects.

### 5. Pollution Screening
Provides a simple heuristic screening indicator based on the number of estimated unique trash objects:

- 0: No trash detected
- 1–2: Low
- 3–5: Moderate
- More than 5: High

**Note:** These thresholds are illustrative and are not scientifically validated environmental pollution measurements.

### 6. PDF Reports
Generate downloadable PDF reports containing analysis information, detection statistics, class-wise breakdown and relevant results.

## 🧠 Model Information

OceanEye AI uses a pretrained marine-trash detection model from FathomNet, developed with MBARI research contributions.

- Architecture: YOLOv8x
- Model: `trash_mbari_09072023_640imgsz_50epochs_yolov8.pt`
- Model repository: [FathomNet Trash Detector](https://huggingface.co/FathomNet/trash-detector)
- Model license: CC BY 4.0

The model supports multiple marine object classes, including trash, fish, crab, eel, shark, jellyfish and other marine categories.

## 🛠️ Technology Stack

- Python
- Streamlit
- YOLOv8 (Ultralytics)
- ByteTrack
- OpenCV
- PyTorch
- Hugging Face Hub
- NumPy
- Pandas
- Pillow
- ReportLab

## ⚙️ Installation and Execution

Clone the repository:

```bash
git clone https://github.com/Srivaishnavi-M-K/OceanEye-AI.git
cd OceanEye-AI
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

The pretrained model is downloaded from Hugging Face when the application initializes.

## 📊 Project Outcomes

OceanEye AI demonstrates an integrated image and video analysis workflow for marine debris detection.

The prototype includes:
- Image and video detection.
- Bounding-box visualization.
- ByteTrack-based object tracking.
- Unique-object analytics.
- Heuristic pollution screening.
- Downloadable annotated outputs and PDF reports.

Initial functional testing demonstrated tracking of one trash object across a 50-frame test video. This is a prototype test, not a comprehensive model accuracy evaluation.

## ⚠️ Limitations

- Detection performance depends on image quality, lighting, visibility and model training data.
- The model identifies a general trash category and does not guarantee detailed plastic-type classification.
- Unique-object tracking provides estimates and may be affected by occlusion or missed detections.
- Pollution screening thresholds are illustrative and not scientifically validated.
- Model inference currently uses CPU execution in the application.

## 🔮 Future Enhancements

- Evaluate detection performance using labelled datasets and standard metrics.
- Improve tracking under occlusion and challenging underwater conditions.
- Add detection history and CSV export.
- Explore explainability techniques such as Grad-CAM where appropriate.
- Integrate location metadata and pollution hotspot visualization.
- Explore real-time underwater camera integration.
- Develop and validate a dedicated pollution-level classification model.

## 📜 Third-Party Acknowledgements

OceanEye AI uses third-party models and open-source software. Please refer to [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for acknowledgements and licensing information.

## 👩‍💻 Project Team

**Students**
- Srivaishnavi M K
- Srigouri Kondavadhani Srinath

**Project Mentor:** Vishwas

**Institution:** K S Institute of Technology

---

*OceanEye AI – Using AI to support cleaner and healthier oceans.* 🌊
