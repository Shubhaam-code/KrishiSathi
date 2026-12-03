# KrishiSathi AI

An AI-powered agricultural assistance platform for crop leaf disease detection, visual explainability, and bilingual (English & Hindi) farmer advisories.

## Implemented Features (ML & Disease Detection Module)

- **Crop Disease Detection (MobileNetV2 Transfer Learning):**
  - Baseline 15-class PlantVillage model (**95.81% validation accuracy**, **0.9992 Macro ROC-AUC**).
  - Expanded 70-class multi-crop model (**96.61% validation accuracy**, **98.35% training accuracy** across 18 crops including Rice, Wheat, Cotton, Mango, Tomato, Potato, Apple, Corn, Grape, and more).
- **Explainable AI (Grad-CAM):** Visualizes the exact diseased leaf regions driving each prediction.
- **Bilingual Farmer Advisory (English & हिंदी):** Provides structured 4-part guidance (*What happened*, *Why it happened*, *What to do now*, *How to prevent it in future*) with offline verified knowledge base support and optional Vision AI fallback.
- **Image Preprocessing & Dataset Pipeline:** Automated 70/15/15 stratified splitting, corrupted-image filtering, Gaussian denoising, HSV leaf segmentation, and data augmentation.
- **FastAPI Service & Interactive Web UI:** Live upload, Grad-CAM overlay, language toggle (`English` / `हिंदी`), and follow-up farmer Q&A (`/ask`).

## Project Structure

```text
KrishiSathi/
├── ml/
│   ├── requirements-ml.txt          # ML dependencies
│   ├── verify_env.py                # Environment verification script
│   ├── README.md                    # Detailed ML workflows & commands
│   ├── data/                        # Dataset preparation (70/15/15) & DataLoaders
│   ├── preprocessing/               # Resizing, denoising, HSV segmentation, augmentation
│   ├── training/                    # MobileNetV2 training & checkpointing pipeline
│   ├── evaluation/                  # Metrics, confusion matrix, ROC curves, Grad-CAM
│   ├── inference/                   # FastAPI server, bilingual advisories, CLI & Web UI
│   └── tests/                       # Automated pytest suite (19/19 passing)
└── progress-reports/                # Team weekly progress reports
```

## Quick Start

1. **Install ML dependencies & verify environment:**
   ```powershell
   pip install -r ml/requirements-ml.txt
   python -m ml.verify_env
   ```

2. **Start the FastAPI Web App & Demo UI:**
   ```powershell
   uvicorn ml.inference.api:app --reload
   ```
   Open **http://127.0.0.1:8000/** in your browser to upload a leaf image and view predictions, Grad-CAM heatmaps, and English/Hindi advisories.

3. **Run automated tests:**
   ```powershell
   python -m pytest ml/tests -v
   ```

## Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## License
This project is under active development.
