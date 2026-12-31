# 🌊 OceanEye AI
### AI-Powered Marine Trash Detection

OceanEye AI is an academic computer vision prototype designed to detect possible marine trash in underwater images and videos using a pretrained YOLOv8 deep learning model.

The application combines object detection, video tracking, analytics, geographical mapping, explainability and scientific evaluation to support marine pollution screening.

## ✨ Features

- **Image Detection:** Detect marine objects with bounding boxes, predicted labels and confidence scores.
- **Video Detection:** Analyse video frames and generate annotated video outputs.
- **Object Tracking:** Uses ByteTrack to track objects across video frames and estimate unique objects.
- **Analytics Dashboard:** Visualise detection statistics and analysis trends.
- **Geographical Mapping:** Explore locations using GPS coordinates, image metadata and map selection.
- **AI Assistant:** Offline marine-science assistant with 200 curated questions across 10 categories.
- **Explainability:** Explore individual detection results and model predictions.
- **Scientific Evaluation:** Calculate binary classification metrics using user-provided ground truth.
- **Analysis History:** Review previous analyses and export reports.
- **PDF and CSV Reports:** Download analysis results and reports.

## 🧠 Model Information

OceanEye AI uses the pretrained **FathomNet Trash Detector**.

- Architecture: YOLOv8x
- Model: `trash_mbari_09072023_640imgsz_50epochs_yolov8.pt`
- Model repository: [FathomNet Trash Detector](https://huggingface.co/FathomNet/trash-detector)
- Model hosting: Hugging Face Hub
- Attribution: FathomNet and MBARI researchers
- Model license recorded in project metadata: CC BY 4.0

The pretrained model weights are downloaded when required and are not included in this GitHub source package.

## 🎥 Video Tracking

OceanEye AI integrates ByteTrack for object tracking across video frames.

It provides:
- Object tracking IDs.
- Frame-level detection statistics.
- Estimated unique objects.
- Estimated unique trash objects.

Tracking results are estimates and may be affected by occlusion or missed detections.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web application |
| YOLOv8 | Object detection |
| ByteTrack | Object tracking |
| PyTorch | Deep learning |
| Hugging Face Hub | Model access |
| OpenCV | Image and video processing |
| NumPy and Pandas | Data processing |
| Plotly | Data visualisation |
| SQLite | Local data persistence |
| ReportLab | PDF generation |

## 🎨 Application Theme

OceanEye AI uses a light interface with:
- White background.
- Light blue secondary sections.
- Ocean-blue primary accents.
- Dark navy text.

The theme is configured through `.streamlit/config.toml`.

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

FFmpeg is recommended for browser-compatible video conversion.

## 🔐 API Configuration

The offline AI assistant works without an API key or paid API credits.

The optional API assistant configuration uses `OPENAI_API_KEY`, when configured and supported by the application.

API keys must be stored securely using environment variables or Streamlit secrets. Never upload actual API keys, `.env` files or `secrets.toml` containing credentials to GitHub.

## 📁 Project Structure

```text
OceanEye-AI/
├── app.py
├── requirements.txt
├── README.md
├── THIRD_PARTY_NOTICES.md
├── .gitignore
├── packages.txt
├── runtime.txt
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── config/
│   ├── __init__.py
│   └── model_config.py
├── data/
│   └── .gitkeep
├── models/
│   └── README.md
└── modules/
    ├── __init__.py
    ├── ai_assistant.py
    ├── analytics.py
    ├── confidence.py
    ├── database.py
    ├── evaluation.py
    ├── explainability.py
    ├── exports.py
    ├── history.py
    ├── image_detection.py
    ├── mapping.py
    ├── model_loader.py
    ├── ocean_knowledge_base.py
    └── video_detection.py
```

## ⚠️ Scientific Limitations

OceanEye AI is an academic prototype.

- Model predictions are not verified environmental observations.
- Confidence scores are not accuracy scores.
- Pollution screening thresholds are heuristic and are not scientifically validated pollution measurements.
- Object tracking may lose or reassign tracking IDs.
- Geographic results depend on the accuracy of supplied coordinates or metadata.
- Scientific evaluation requires independent, human-verified labels.
- The current evaluation page calculates binary-label metrics and does not calculate detection mAP.

## 🔮 Future Enhancements

- Multi-image batch detection.
- Custom labels for individual detections.
- Improved geographical pollution analysis.
- Enhanced explainability.
- Improved tracking under challenging underwater conditions.
- Expanded AI assistant capabilities.
- Further scientific validation using labelled datasets.

## 📜 Third-Party Acknowledgements

OceanEye AI uses third-party machine learning models and open-source software.

Please refer to [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for acknowledgements and licensing information.

## 👩‍💻 Project Team

**Students**
- Srivaishnavi M K
- Srigouri Kondavadhani Srinath

**Project Mentor:** Vishwas

**Institution:** K S Institute of Technology

---

*OceanEye AI — Using AI to support cleaner and healthier oceans. 🌊*
