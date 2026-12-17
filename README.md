# 🌊 OceanEye AI – AI-Powered Marine Trash Detection

## Project Overview
OceanEye AI is a computer vision application designed to detect marine trash in images and videos using a pretrained YOLOv8 object detection model.

The project aims to support marine pollution monitoring through automated visual detection.

## Features
- Image-based marine trash detection.
- Video-based, frame-by-frame detection.
- Bounding boxes around detected objects.
- Detection confidence scores.
- Adjustable confidence threshold.
- Downloadable annotated images and processed videos.

## Technology Stack
- Python
- YOLOv8
- PyTorch
- Streamlit
- OpenCV
- Hugging Face Hub
- Google Colab

## Model
This project uses the FathomNet marine trash detection model.

Model repository: https://huggingface.co/FathomNet/trash-detector

The model includes a `trash` detection category alongside marine-life categories. It does not identify individual plastic types.

Model attribution and license: CC BY 4.0. Please retain the required attribution.

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
streamlit run app.py
```

The model weights are downloaded automatically from Hugging Face when the application starts.

## Project Limitations
- Detection accuracy depends on image quality, lighting and visibility.
- Low confidence thresholds can produce false positives.
- Video detection counts objects across processed frames, not unique physical objects.
- The application is a prototype and is not a substitute for professional marine pollution surveys.

## Future Enhancements
- Improve detection of smaller marine debris.
- Train on additional marine plastic datasets.
- Add plastic-type classification.
- Improve video analytics and reporting.
- Integrate real-time marine monitoring.

## Author
Developed as an academic capstone project.

**OceanEye AI – Towards Cleaner Oceans 🌊**
