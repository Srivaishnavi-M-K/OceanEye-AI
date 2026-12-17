# 🌊 OceanEye AI – AI-Powered Marine Trash Detection

## Project Overview

OceanEye AI is a computer vision application designed to detect marine trash in underwater images and videos using a pretrained YOLOv8 object detection model.

The project aims to support marine pollution monitoring through automated visual detection and analysis.

## Features

- Image-based marine trash detection.
- Video-based, frame-by-frame detection.
- Bounding boxes around detected objects.
- Detection confidence scores.
- Adjustable confidence threshold.
- Downloadable annotated images and processed videos.

## Technology Stack

- Python
- YOLOv8 (Ultralytics)
- PyTorch
- Streamlit
- OpenCV
- Hugging Face Hub
- Google Colab

## AI Model and Attribution

OceanEye AI uses a publicly available pretrained marine trash detection model from FathomNet.

- **Model repository:** [FathomNet Trash Detector](https://huggingface.co/FathomNet/trash-detector)
- **Model architecture:** YOLOv8x
- **Model weights:** `trash_mbari_09072023_640imgsz_50epochs_yolov8.pt`
- **Original research/model development:** MBARI researchers
- **Model card license:** Creative Commons Attribution 4.0 International (CC BY 4.0)

The model contains 13 detection categories, including `trash` and several marine-life categories.

The model detects general trash and does not independently identify specific plastic types.

The pretrained model is downloaded automatically from Hugging Face when the application starts.

Attribution: FathomNet / Monterey Bay Aquarium Research Institute (MBARI), as identified in the original model repository.

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Srivaishnavi-M-K/OceanEye-AI.git
cd OceanEye-AI
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
streamlit run app.py
```

The model weights are downloaded automatically from Hugging Face when the application starts. An internet connection is required for the initial download.

## Project Limitations

- Detection accuracy depends on image quality, lighting and underwater visibility.
- Low confidence thresholds can produce false positives.
- Video detection counts objects across processed frames, not unique physical objects.
- The model detects a general trash category rather than individual plastic types.
- The application is an academic prototype and is not a substitute for professional marine pollution surveys.

## Future Enhancements

- Improve detection of smaller marine debris.
- Fine-tune the model using additional marine waste datasets.
- Add plastic-type classification.
- Develop advanced video analytics and environmental reporting.
- Integrate real-time marine monitoring.

## Licensing and Third-Party Software

The pretrained FathomNet model has its own license and attribution requirements. Other software components, including Ultralytics YOLO and Streamlit, are governed by their respective licenses and terms.

Please refer to the original repositories and their license documents before redistributing or commercially using this project.

See `THIRD_PARTY_NOTICES.md` for third-party acknowledgements and licensing information.

## Author

Developed as an academic capstone project.

**OceanEye AI – Towards Cleaner Oceans 🌊**
