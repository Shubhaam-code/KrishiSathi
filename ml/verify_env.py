"""Verify that all KrishiSathi ML dependencies are installed and compatible."""

from __future__ import annotations

import importlib
import sys
from typing import Dict, List, Tuple

REQUIRED_PACKAGES: List[Tuple[str, str]] = [
    ("torch", "PyTorch"),
    ("torchvision", "TorchVision"),
    ("cv2", "OpenCV"),
    ("PIL", "Pillow"),
    ("sklearn", "scikit-learn"),
    ("xgboost", "XGBoost"),
    ("numpy", "NumPy"),
    ("pandas", "pandas"),
    ("matplotlib", "Matplotlib"),
    ("seaborn", "seaborn"),
    ("kagglehub", "kagglehub"),
]


def check_environment() -> Dict[str, str]:
    """Import each required ML package and return {display_name: version}."""
    versions: Dict[str, str] = {}
    missing: List[str] = []

    for module_name, display_name in REQUIRED_PACKAGES:
        try:
            mod = importlib.import_module(module_name)
            versions[display_name] = getattr(mod, "__version__", "installed")
        except ImportError:
            missing.append(display_name)

    if missing:
        raise RuntimeError(
            f"Missing ML dependencies: {', '.join(missing)}. "
            "Run: pip install -r ml/requirements-ml.txt"
        )
    return versions


def main() -> None:
    """Print Python version, package versions, and PyTorch device status."""
    print(f"Python: {sys.version.split()[0]}")
    versions = check_environment()
    for name, version in versions.items():
        print(f"  - {name}: {version}")

    import torch

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"PyTorch compute device: {device}")
    print("ML environment check passed.")


if __name__ == "__main__":
    main()
