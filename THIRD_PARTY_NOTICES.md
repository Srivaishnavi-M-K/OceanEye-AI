# Third-Party Notices – OceanEye AI

OceanEye AI uses third-party machine learning models, frameworks and open-source software. This document acknowledges the major third-party components used in the project.

## 1. FathomNet Marine Trash Detection Model

- **Provider:** FathomNet
- **Research contribution:** MBARI
- **Model:** `trash_mbari_09072023_640imgsz_50epochs_yolov8.pt`
- **Architecture:** YOLOv8x
- **Repository:** https://huggingface.co/FathomNet/trash-detector
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)

The pretrained model is used for detecting marine objects, including the general trash category.

Attribution: FathomNet and MBARI, for the marine-trash detection model and associated research contributions.

License: https://creativecommons.org/licenses/by/4.0/

## 2. Ultralytics YOLO

- **Component:** Ultralytics YOLO
- **Purpose:** Object detection and tracking framework
- **Website:** https://www.ultralytics.com/
- **Licensing:** Ultralytics offers AGPL-3.0 and Enterprise licensing options.

OceanEye AI uses the Ultralytics framework for model inference and ByteTrack-based object tracking.

Users should review the applicable license terms for their intended use.

## 3. Streamlit

- **Component:** Streamlit
- **Purpose:** Web application framework
- **Website:** https://streamlit.io/
- **License:** Apache License 2.0

## 4. PyTorch

- **Component:** PyTorch
- **Purpose:** Deep learning framework used by the YOLO model.
- **Website:** https://pytorch.org/
- **License:** Refer to the official project license.

## 5. OpenCV

- **Component:** OpenCV
- **Purpose:** Image and video processing.
- **Website:** https://opencv.org/
- **License:** Apache License 2.0 for current OpenCV releases.

## 6. Hugging Face Hub

- **Component:** Hugging Face Hub
- **Purpose:** Downloading the pretrained model checkpoint.
- **Website:** https://huggingface.co/
- **License:** Refer to the official project license.

## 7. Other Dependencies

OceanEye AI also uses the following Python libraries:

- NumPy – numerical computing.
- Pandas – data handling and analytics.
- Pillow – image handling.
- ReportLab – PDF report generation.

Please refer to each project's official documentation and license for applicable terms.

## Disclaimer

OceanEye AI is an academic prototype developed for educational and demonstration purposes.

This document provides acknowledgements and general licensing information. It is not legal advice or a complete legal audit. Users should independently review the applicable licenses and obligations before redistribution or commercial deployment.
