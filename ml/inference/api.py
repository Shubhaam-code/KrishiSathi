"""FastAPI service for MobileNetV2 crop disease prediction."""

from __future__ import annotations

import io
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Tuple

import torch
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from PIL import Image, UnidentifiedImageError

from ml.evaluation.evaluate_model import load_trained_model
from ml.inference.predict import build_inference_transform

DEFAULT_CHECKPOINT = Path(
    os.getenv("KRISHISATHI_MODEL_PATH", "ml/models/mobilenetv2_best.pt")
)

app = FastAPI(
    title="KrishiSathi Disease Detection API",
    description="MobileNetV2 inference API for crop leaf disease classification.",
    version="1.0.0",
)


@lru_cache(maxsize=2)
def get_model_bundle(
    checkpoint_path: str,
) -> Tuple[torch.nn.Module, Dict[int, str], int, torch.device]:
    """Load and cache the trained model, class mapping, and image size."""
    path = Path(checkpoint_path)
    if not path.is_file():
        raise FileNotFoundError(f"Model checkpoint not found at {path}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, checkpoint = load_trained_model(path, device)
    idx_to_class = {idx: name for name, idx in checkpoint["class_to_idx"].items()}
    image_size = int(checkpoint.get("config", {}).get("image_size", 224))
    return model, idx_to_class, image_size, device


def predict_pil_image(
    image: Image.Image,
    checkpoint_path: Path = DEFAULT_CHECKPOINT,
    top_k: int = 3,
) -> Dict[str, Any]:
    """Run disease prediction on an in-memory PIL image."""
    model, idx_to_class, image_size, device = get_model_bundle(str(checkpoint_path))
    tensor = build_inference_transform(image_size)(image.convert("RGB"))
    tensor = tensor.unsqueeze(0).to(device)

    with torch.no_grad():
        logits = model(tensor)
        probs = torch.softmax(logits, dim=1).squeeze(0)

    k = min(max(1, top_k), len(idx_to_class))
    top_probs, top_indices = torch.topk(probs, k=k)

    predictions: List[Dict[str, Any]] = [
        {
            "class": idx_to_class[int(idx)],
            "confidence": round(float(prob), 6),
        }
        for prob, idx in zip(top_probs.cpu(), top_indices.cpu())
    ]
    return {
        "predicted_class": predictions[0]["class"],
        "confidence": predictions[0]["confidence"],
        "top_k": predictions,
    }


@app.get("/health")
def health_check() -> Dict[str, Any]:
    """Report API health and checkpoint availability."""
    return {
        "status": "ok",
        "model_available": DEFAULT_CHECKPOINT.is_file(),
        "checkpoint_path": str(DEFAULT_CHECKPOINT),
    }


@app.post("/predict")
async def predict_endpoint(
    file: UploadFile = File(...),
    top_k: int = Query(default=3, ge=1, le=15),
) -> Dict[str, Any]:
    """Predict crop disease from an uploaded leaf image."""
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        image = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(status_code=400, detail="Invalid image file.") from exc

    try:
        result = predict_pil_image(image, checkpoint_path=DEFAULT_CHECKPOINT, top_k=top_k)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return {"filename": file.filename, **result}
