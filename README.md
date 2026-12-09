# KrishiSathi AI

An AI-powered agricultural assistance platform for crop leaf disease detection, visual explainability, and bilingual (English & Hindi) farmer advisories.

## Implemented Features (ML & Disease Detection Module)

- **Crop Disease Detection (MobileNetV2 Transfer Learning):**
  - Baseline 15-class PlantVillage model (**95.81% validation accuracy**, **0.9992 Macro ROC-AUC**).
  - Expanded 70-class multi-crop model (**96.61% validation accuracy**, **98.35% training accuracy** across 18 crops including Rice, Wheat, Cotton, Mango, Tomato, Potato, Apple, Corn, Grape, and more).
- **Indian Soil Classification (MobileNetV2 Transfer Learning):**
  - 8-class Indian soil classifier (**88.00% validation accuracy** across Alluvial, Black, Cinder, Clay, Laterite, Peat, Red, and Yellow soils) with recommended crops, fertilizer tips, and soil care.
- **Explainable AI (Grad-CAM):** Visualizes the exact diseased leaf or soil texture regions driving each prediction.
- **Bilingual Farmer Advisory (English & हिंदी):** Provides structured 4-part guidance (*What happened*, *Why it happened / Best Crops*, *What to do now*, *How to prevent / Long-term Soil Care*) with offline verified knowledge base support and optional Vision AI fallback.
- **Image Preprocessing & Dataset Pipeline:** Automated 70/15/15 stratified splitting, corrupted-image filtering, Gaussian denoising, HSV leaf segmentation, AVIF/JPG/PNG/WEBP decoding, and data augmentation.
- **FastAPI Service & Interactive Web UI:** Landing page (`/`), interactive Leaf & Soil testing demo (`/demo`), Swagger docs (`/docs`), and follow-up farmer Q&A (`/ask`).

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
│   ├── inference/                   # FastAPI server, bilingual leaf/soil advisories & Web UI
│   └── tests/                       # Automated pytest suite (20/20 passing)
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
   Open **http://127.0.0.1:8000/** for the landing page or **http://127.0.0.1:8000/demo** for the Leaf Disease & Indian Soil testing UI.

3. **Run automated tests:**
   ```powershell
   python -m pytest ml/tests -v
   ```

## Team & Individual Progress Reports

Click any team member's progress file below to view their weekly updates:

| Team Member | Registration No. | Role | Progress Report |
| --- | --- | --- | --- |
| **Nayansi Anand** | 24MEI10051 | Literature Review & Documentation Lead | [View Progress](./progress-reports/NAYANSI_ANAND.md) |
| **Alok Nath Singh** | 24BCE10653 | Testing & Analytics Lead | [View Progress](./progress-reports/ALOK_NATH_SINGH.md) |
| **Sudhanshu Singh** | 24BCY10410 | Security & DevOps Lead | [View Progress](./progress-reports/SUDHANSHU_SINGH.md) |
| **Shivam Singh** | 24BCE11052 | Backend Architecture & API Development Lead | [View Progress](./progress-reports/SHIVAM_SINGH.md) |
| **Amrit Raj Singh** | 24BCE10499 | Market Intelligence & Data Analytics Lead | [View Progress](./progress-reports/AMRIT_RAJ_SINGH.md) |
| **Shubham Narayan** | 24BCE10894 | Machine Learning & Computer Vision Lead | [View Progress](./progress-reports/SHUBHAM_NARAYAN.md) |

## Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## License
This project is under active development.

## Testing, analytics and monitoring (Alok Nath Singh — Issues #9–#15)

- Testing and CI instructions: [`docs/testing-guide.md`](docs/testing-guide.md)
- Profit analytics and logging: [`docs/analytics-and-monitoring.md`](docs/analytics-and-monitoring.md)
- API/model benchmarks: [`tests/benchmarks/README.md`](tests/benchmarks/README.md)
- Personal progress: [`progress-reports/ALOK_NATH_SINGH.md`](progress-reports/ALOK_NATH_SINGH.md)

Install development dependencies with `pip install -r requirements-dev.txt`, run `python -m pytest`, and build the dashboard with `cd frontend && npm ci && npm run build`.
