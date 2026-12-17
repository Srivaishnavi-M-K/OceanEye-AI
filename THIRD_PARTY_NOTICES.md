# Third-Party Notices – OceanEye AI

OceanEye AI uses the following third-party models and software components.

## 1. FathomNet Marine Trash Detection Model

- Repository: https://huggingface.co/FathomNet/trash-detector
- Model file: `trash_mbari_09072023_640imgsz_50epochs_yolov8.pt`
- Architecture: YOLOv8x
- Model card license: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Attribution: FathomNet / Monterey Bay Aquarium Research Institute (MBARI), as identified in the original model repository.

The model is used as a pretrained object detector in OceanEye AI. Its original training and development are credited to the respective researchers.

## 2. Ultralytics YOLO

- Website: https://www.ultralytics.com/
- Documentation: https://docs.ultralytics.com/
- Licensing: AGPL-3.0 and Enterprise licensing options.

OceanEye AI uses the Ultralytics YOLO framework to load and run the pretrained detection model. Refer to Ultralytics' official licensing information for applicable terms.

## 3. Streamlit

- Website: https://streamlit.io/
- License: Apache License 2.0.

Streamlit is used to build the application's web interface.

## 4. Other Dependencies

OceanEye AI also uses open-source Python packages, including:

- PyTorch
- OpenCV
- Hugging Face Hub
- NumPy
- Pillow

Each dependency is subject to its own license and terms. Refer to the respective project repositories for details.

## Disclaimer

This file provides third-party acknowledgements and general licensing information. It is not legal advice or a declaration that every component is licensed under a single project-wide license.

Users should review the original license documents before redistributing or commercially using any third-party component.
