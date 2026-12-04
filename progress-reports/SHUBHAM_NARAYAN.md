# Progress Report - Shubham Narayan (24BCE10894)

**Role:** Machine Learning & Computer Vision Lead  
**Assigned Issues:** 5 issues (GitHub Issues `#35`–`#39`)

---

## Weekly Progress Updates

### Week 1 (Date: 03 / 12 / 2026)

#### Tasks Completed
- [x] Issue #35 (PR #46): Configure ML Development Environment (`ml/requirements-ml.txt`, `ml/verify_env.py`, `ml/README.md`)
- [x] Issue #36 (PR #45): Prepare PlantVillage Dataset (`ml/data/prepare_plantvillage.py`, `ml/data/dataset_loader.py`, `ml/data/dataset_stats.json`, `ml/data/README.md`)

#### Work Done This Week
```
- Configured Python 3.13 compatible ML dependencies (PyTorch, TorchVision, OpenCV, scikit-learn, XGBoost, Pillow, Matplotlib, seaborn, kagglehub, pytest).
- Implemented automated environment verification script (ml/verify_env.py).
- Organized PlantVillage dataset (20,638 images across 15 crop disease classes) into stratified 70/15/15 train (14,440), val (3,089), and test (3,109) splits.
- Added corrupted image verification and inverse-frequency class weights helper.
```

#### Challenges Faced
```
- TensorFlow is not supported on Python 3.13; standardized the vision pipeline on PyTorch + TorchVision with an optional TensorFlow note for Python <3.13.
- Cleaned duplicate nested PlantVillage directory from Kaggle download.
```

---

### Week 2 (Date: 03 / 12 / 2026)

#### Tasks Completed
- [x] Issue #37 (PR #47): Implement Image Preprocessing Pipeline (`ml/preprocessing/image_processing.py`)
- [x] Issue #38 (PR #43): Create Model Training Scripts (`ml/training/train_disease_model.py`)

#### Work Done This Week
```
- Built image resizing (224x224), ImageNet normalization, Gaussian noise removal, HSV leaf segmentation, and data augmentation utilities.
- Built MobileNetV2 transfer learning training pipeline with frozen backbone head training, top-layer fine-tuning, ReduceLROnPlateau scheduler, checkpointing, and CSV metrics logging.
- Trained on Kaggle T4 GPU (CUDA) for 15 epochs (10 head training + 5 fine-tuning), achieving 95.81% validation accuracy (val_loss=0.1264).
```

#### Challenges Faced
```
- Local machine had CPU-only PyTorch; completed GPU training on Kaggle T4 CUDA via kagglehub and saved best weights locally.
```

---

### Week 3 (Date: 03 / 12 / 2026)

#### Tasks Completed
- [x] Issue #39 (PR #44): Implement Model Evaluation Metrics (`ml/evaluation/metrics.py`, `ml/evaluation/evaluate_model.py`, `ml/evaluation/gradcam.py`, `ml/inference/predict.py`)

#### Work Done This Week
```
- Implemented accuracy, precision, recall, F1-score, multi-class ROC-AUC, confusion matrix heatmap, ROC curve plots, and JSON/Markdown report generation.
- Evaluated mobilenetv2_best.pt on 4,127 held-out validation images: 95.8081% accuracy, 0.9571 Macro-F1, 0.9992 Macro ROC-AUC.
- Added FastAPI web app (`ml/inference/api.py`, `ml/inference/static/index.html`) with bilingual (English & हिंदी) 4-part farmer advisories (`ml/inference/advisories.py`), Grad-CAM heatmap overlay, and hybrid AI Q&A (`ml/inference/llm_advisor.py`).
- Trained expanded 70-class (18 Indian & global crops) MobileNetV2 model on Kaggle T4 GPU, achieving **96.61% validation accuracy** (98.35% train accuracy).
- Added 20 automated pytest unit tests across all ML modules (20/20 passing).
- Extended KrishiSathi with **Indian Soil Classification** (`soil_mobilenetv2_best.pt`, 8 clean soil classes, **88.00% validation accuracy**), bilingual soil & crop advisories (`ml/inference/soil_advisories.py`), `POST /predict-soil`, AVIF image support (`pillow-avif-plugin`), main landing page (`/`), and separate Leaf/Soil demo UI (`/demo`).
```

---

## Overall Summary

### Total Issues Assigned: 5
### Issues Completed: 5/5
### Issues In Progress: 0/5
### Issues Not Started: 0/5

### Key Achievements
```
- End-to-end Crop Disease Detection & Indian Soil Classification ML pipelines merged/ready (PRs #43, #44, #45, #46, #47, #48, #50).
- 95.81% validation accuracy (15-class leaf baseline, 0.9992 Macro ROC-AUC), 96.61% validation accuracy (70-class 18-crop leaf model), and 88.00% validation accuracy (8-class Indian soil model).
- Grad-CAM explainability, bilingual (English & Hindi) Leaf & Soil demo UI (`/demo`), and 20/20 passing unit tests.
```

### Skills Learned
```
- PyTorch & TorchVision transfer learning (MobileNetV2)
- OpenCV HSV segmentation & Gaussian filtering
- Model evaluation (ROC-AUC, confusion matrix, Grad-CAM) and FastAPI serving
```
