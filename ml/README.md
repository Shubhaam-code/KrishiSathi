# KrishiSathi ML Setup & Workflows

Machine Learning modules for crop disease detection, dataset preparation, evaluation, and explainability.

## 1. Environment Setup

Create and activate a virtual environment, then install ML dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r ml/requirements-ml.txt
```

Verify installation and device availability:

```powershell
python -m ml.verify_env
```

> **Python Compatibility Note:** All core KrishiSathi vision and tabular modules run on **Python 3.10–3.13** using PyTorch, TorchVision, OpenCV, scikit-learn, and XGBoost. TensorFlow is listed as an optional dependency for Python `<3.13`.

## 2. Project Structure

```text
ml/
├── requirements-ml.txt          # ML dependencies
├── verify_env.py                # Environment & version verification script
├── data/
│   ├── prepare_plantvillage.py  # Download, verify, and split (70/15/15)
│   └── dataset_loader.py        # PyTorch DataLoader & class weights
├── preprocessing/
│   └── image_processing.py      # Resize, denoise, HSV segmentation, augmentation
├── training/
│   └── train_disease_model.py   # MobileNetV2 transfer learning pipeline
├── evaluation/
│   ├── metrics.py               # Accuracy, P/R/F1, CM, ROC, reports
│   ├── evaluate_model.py        # Evaluate checkpoint on validation set
│   └── gradcam.py               # Grad-CAM explainability overlay
├── inference/
│   ├── api.py                   # FastAPI server (/, /demo, /health, /predict, /predict-soil, /ask)
│   ├── advisories.py            # Bilingual (EN/HI) 4-part farmer advisories (38+ classes)
│   ├── soil_advisories.py       # Bilingual (EN/HI) Indian soil & crop recommendations
│   ├── llm_advisor.py           # Hybrid AI + offline fallback advisor
│   ├── predict.py               # Single-image Top-K prediction CLI
│   └── static/
│       ├── home.html            # Main landing page (/)
│       └── index.html           # Interactive Leaf & Soil demo UI (/demo)
└── tests/                       # Unit tests (pytest)
```

## 3. Common Commands

- **Prepare 70/15/15 dataset splits:**
  ```powershell
  python -m ml.data.prepare_plantvillage --source-dir ml/data/PlantVillage --output-dir ml/data/splits --verify-images
  ```
- **Train MobileNetV2 model:**
  ```powershell
  python ml/training/train_disease_model.py --data-dir ml/data/PlantVillage --epochs 10 --fine-tune-epochs 5 --num-workers 0
  ```
- **Evaluate checkpoint:**
  ```powershell
  python -m ml.evaluation.evaluate_model --checkpoint ml/models/mobilenetv2_best.pt --data-dir ml/data/PlantVillage
  ```
- **Run single-image prediction & Grad-CAM:**
  ```powershell
  python -m ml.inference.predict --image path/to/leaf.jpg
  python -m ml.evaluation.gradcam --image path/to/leaf.jpg
  ```
- **Start FastAPI Web UI & API:**
  ```powershell
  uvicorn ml.inference.api:app --reload
  ```
  (Open **http://127.0.0.1:8000/** or **http://127.0.0.1:8000/demo**)
- **Run ML unit tests:**
  ```powershell
  python -m pytest ml/tests -v
  ```
