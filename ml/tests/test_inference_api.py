"""Unit tests for the FastAPI disease detection inference API."""

from __future__ import annotations

import io
from pathlib import Path

import torch
from fastapi.testclient import TestClient
from PIL import Image
from torchvision import models

import ml.inference.api as api_module
from ml.inference.advisories import DISEASE_ADVISORIES, get_disease_advisory


def _create_dummy_checkpoint(path: Path) -> Path:
    model = models.mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = torch.nn.Sequential(
        torch.nn.Dropout(p=0.2),
        torch.nn.Linear(in_features, 2),
    )
    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "class_to_idx": {"healthy": 0, "diseased": 1},
            "config": {"image_size": 224, "dropout": 0.2},
        },
        path,
    )
    return path


def test_health_and_predict_endpoints(tmp_path: Path, monkeypatch) -> None:
    ckpt = _create_dummy_checkpoint(tmp_path / "dummy.pt")
    monkeypatch.setattr(api_module, "DEFAULT_CHECKPOINT", ckpt)
    api_module.get_model_bundle.cache_clear()

    client = TestClient(api_module.app)

    ui_res = client.get("/")
    assert ui_res.status_code == 200
    assert "KrishiSathi AI" in ui_res.text

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["model_available"] is True

    buf = io.BytesIO()
    Image.new("RGB", (128, 128), color=(40, 150, 50)).save(buf, format="PNG")
    buf.seek(0)

    resp = client.post(
        "/predict?top_k=2&include_gradcam=true",
        files={"file": ("leaf.png", buf, "image/png")},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["predicted_class"] in {"healthy", "diseased"}
    assert len(payload["top_k"]) == 2
    assert "advisory" in payload and len(payload["advisory"]["actions"]) >= 1
    assert isinstance(payload["gradcam_base64"], str) and len(payload["gradcam_base64"]) > 20


def test_all_15_plantvillage_advisories_defined() -> None:
    assert len(DISEASE_ADVISORIES) == 15
    adv = get_disease_advisory("Potato___Early_blight")
    assert "Aloo" in adv["display_name"]
    assert adv["is_healthy"] is False
    assert len(adv["actions"]) >= 2


def test_predict_rejects_invalid_image() -> None:
    client = TestClient(api_module.app)
    resp = client.post(
        "/predict",
        files={"file": ("bad.txt", io.BytesIO(b"not-an-image"), "text/plain")},
    )
    assert resp.status_code == 400
