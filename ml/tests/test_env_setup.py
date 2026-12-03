"""Unit tests for ML environment verification and requirements."""

from __future__ import annotations

from pathlib import Path

from ml.verify_env import check_environment


def test_requirements_ml_exists_and_lists_core_libs() -> None:
    req_path = Path("ml/requirements-ml.txt")
    assert req_path.is_file()
    content = req_path.read_text(encoding="utf-8")
    for pkg in ("torch", "torchvision", "scikit-learn", "xgboost", "opencv-python"):
        assert pkg in content


def test_verify_env_imports_all_packages() -> None:
    versions = check_environment()
    assert "PyTorch" in versions
    assert "XGBoost" in versions
    assert "OpenCV" in versions
    assert "scikit-learn" in versions
