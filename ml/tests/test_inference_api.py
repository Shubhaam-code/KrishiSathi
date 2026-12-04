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
from ml.inference.soil_advisories import SOIL_ADVISORIES, get_soil_advisory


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

    root_res = client.get("/")
    assert root_res.status_code == 200
    assert root_res.json()["demo_ui"] == "/demo"

    ui_res = client.get("/demo")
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

    buf.seek(0)
    resp_hi = client.post(
        "/predict?top_k=2&language=hi&use_llm=false",
        files={"file": ("leaf.png", buf, "image/png")},
    )
    assert resp_hi.status_code == 200
    assert resp_hi.json()["advisory"]["language"] == "hi"


def test_all_38_plantvillage_advisories_defined() -> None:
    assert len(DISEASE_ADVISORIES) == 38
    assert "Apple___Apple_scab" in DISEASE_ADVISORIES
    assert "Corn_(maize)___Common_rust_" in DISEASE_ADVISORIES
    adv_en = get_disease_advisory("Potato___Early_blight", language="en")
    adv_hi = get_disease_advisory("Potato___Early_blight", language="hi")
    assert "Potato" in adv_en["display_name"]
    assert "अगेती झुलसा" in adv_hi["display_name"]
    assert adv_en["is_healthy"] is False
    assert len(adv_en["actions"]) >= 2 and len(adv_hi["actions"]) >= 2
    assert len(adv_en["why_it_happened"]) > 10 and len(adv_hi["why_it_happened"]) > 10
    assert len(adv_en["prevention"]) >= 1 and len(adv_hi["prevention"]) >= 1


def test_uncertain_leaf_triggers_guard_and_gemini_vision(
    tmp_path: Path, monkeypatch
) -> None:
    ckpt = _create_dummy_checkpoint(tmp_path / "dummy.pt")
    monkeypatch.setattr(api_module, "DEFAULT_CHECKPOINT", ckpt)
    monkeypatch.setattr(api_module, "CONFIDENCE_THRESHOLD", 0.9999)
    api_module.get_model_bundle.cache_clear()

    client = TestClient(api_module.app)
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color=(50, 140, 50)).save(buf, format="PNG")
    buf.seek(0)

    monkeypatch.setattr("ml.inference.llm_advisor._get_gemini_api_key", lambda: None)
    res_guard = client.post(
        "/predict?language=hi",
        files={"file": ("mango.png", buf, "image/png")},
    )
    assert res_guard.status_code == 200
    assert res_guard.json()["is_uncertain"] is True
    assert res_guard.json()["advisory"]["source"] == "low_confidence_guard"

    monkeypatch.setattr(
        "ml.inference.llm_advisor._call_gemini",
        lambda _p, image=None: (
            '{"display_name": "Mango — Anthracnose", "is_healthy": false, '
            '"summary": "Dark spots on mango leaf.", '
            '"why_it_happened": "High humidity.", '
            '"actions": ["Prune infected twigs."], '
            '"prevention": ["Keep canopy open."]}'
        ),
    )
    buf.seek(0)
    res_vision = client.post(
        "/predict?language=en&use_llm=true",
        files={"file": ("mango.png", buf, "image/png")},
    )
    assert res_vision.status_code == 200
    assert res_vision.json()["advisory"]["source"] == "gemini_vision"
    assert res_vision.json()["advisory"]["display_name"] == "Mango — Anthracnose"


def test_soil_advisories_and_predict_soil_endpoint(tmp_path: Path, monkeypatch) -> None:
    assert len(SOIL_ADVISORIES) >= 8
    adv_hi = get_soil_advisory("Black_Soil", language="hi")
    assert "काली मिट्टी" in adv_hi["display_name"]
    assert "कपास" in adv_hi["recommended_crops"]

    ckpt = _create_dummy_checkpoint(tmp_path / "soil_dummy.pt")
    monkeypatch.setattr(api_module, "SOIL_CHECKPOINT", ckpt)
    monkeypatch.setattr(api_module, "SOIL_CONFIDENCE_THRESHOLD", 0.10)
    api_module.get_model_bundle.cache_clear()

    client = TestClient(api_module.app)
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color=(90, 70, 50)).save(buf, format="PNG")
    buf.seek(0)

    res = client.post(
        "/predict-soil?language=en&use_llm=false",
        files={"file": ("soil.png", buf, "image/png")},
    )
    assert res.status_code == 200
    assert res.json()["advisory"]["source"] == "verified_soil_kb"


def test_ask_endpoint_fallback_and_mock_llm(monkeypatch) -> None:
    client = TestClient(api_module.app)

    # Without GEMINI_API_KEY, cleanly falls back to verified KB
    monkeypatch.setattr("ml.inference.llm_advisor._get_gemini_api_key", lambda: None)
    res_fb = client.post(
        "/ask",
        json={
            "predicted_class": "Potato___Early_blight",
            "confidence": 0.98,
            "question": "When should I spray?",
            "language": "en",
        },
    )
    assert res_fb.status_code == 200
    assert res_fb.json()["source"] == "verified_kb_fallback"

    # With mocked Gemini call, returns hybrid_gemini response
    monkeypatch.setattr(
        "ml.inference.llm_advisor._call_gemini",
        lambda _prompt: "सुबह या शाम के समय हल्का छिड़काव करें।",
    )
    res_llm = client.post(
        "/ask",
        json={
            "predicted_class": "Potato___Early_blight",
            "confidence": 0.98,
            "question": "स्प्रे कब करें?",
            "language": "hi",
        },
    )
    assert res_llm.status_code == 200
    assert res_llm.json()["source"] == "hybrid_gemini"
    assert "सुबह" in res_llm.json()["llm_advice"]


def test_predict_rejects_invalid_image() -> None:
    client = TestClient(api_module.app)
    resp = client.post(
        "/predict",
        files={"file": ("bad.txt", io.BytesIO(b"not-an-image"), "text/plain")},
    )
    assert resp.status_code == 400
