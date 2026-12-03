# PlantVillage Disease Detection Dataset

Prepared dataset structure and utilities for crop disease classification in KrishiSathi.

## Source & Summary
- **Source:** PlantVillage (`emmarex/plantdisease`)
- **Total Classes:** 15 (Pepper, Potato, Tomato)
- **Total Verified Images:** 20,638
- **Split Ratio:** 70% Train (`14,440`) / 15% Validation (`3,089`) / 15% Test (`3,109`), stratified with `seed=42`

## Directory Layout
```text
ml/data/
├── prepare_plantvillage.py   # Download, verify, and split (70/15/15) script
├── dataset_loader.py         # PyTorch DataLoader & class-weights utilities
├── dataset_stats.json        # Machine-readable split counts per class
├── PlantVillage/             # Raw class-organized images (gitignored)
└── splits/                   # Prepared train/val/test folders (gitignored)
    ├── train/
    ├── val/
    └── test/
```

## Class Distribution
| Class | Train | Val | Test | Total |
| --- | ---: | ---: | ---: | ---: |
| `Pepper__bell___Bacterial_spot` | 697 | 149 | 151 | 997 |
| `Pepper__bell___healthy` | 1,034 | 221 | 223 | 1,478 |
| `Potato___Early_blight` | 700 | 150 | 150 | 1,000 |
| `Potato___healthy` | 106 | 22 | 24 | 152 |
| `Potato___Late_blight` | 700 | 150 | 150 | 1,000 |
| `Tomato_Bacterial_spot` | 1,488 | 319 | 320 | 2,127 |
| `Tomato_Early_blight` | 700 | 150 | 150 | 1,000 |
| `Tomato_Late_blight` | 1,336 | 286 | 287 | 1,909 |
| `Tomato_Leaf_Mold` | 666 | 142 | 144 | 952 |
| `Tomato_Septoria_leaf_spot` | 1,239 | 265 | 267 | 1,771 |
| `Tomato_Spider_mites_Two_spotted_spider_mite` | 1,173 | 251 | 252 | 1,676 |
| `Tomato__Target_Spot` | 982 | 210 | 212 | 1,404 |
| `Tomato__Tomato_YellowLeaf__Curl_Virus` | 2,245 | 481 | 482 | 3,208 |
| `Tomato__Tomato_mosaic_virus` | 261 | 55 | 57 | 373 |
| `Tomato_healthy` | 1,113 | 238 | 240 | 1,591 |

## Usage
Prepare splits (optionally downloading and verifying images):
```powershell
python -m ml.data.prepare_plantvillage --source-dir ml/data/PlantVillage --output-dir ml/data/splits --verify-images
```

Load splits in Python:
```python
from ml.data.dataset_loader import create_split_dataloaders, compute_class_weights

train_loader, val_loader, test_loader, class_to_idx = create_split_dataloaders()
class_weights = compute_class_weights()
```
