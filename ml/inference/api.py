"""FastAPI service and demo UI for MobileNetV2 crop disease prediction."""

from __future__ import annotations

import base64
import io
import os
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import torch
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field

try:
    import pillow_avif  # noqa: F401
except ImportError:
    pass

from ml.evaluation.evaluate_model import load_trained_model
from ml.evaluation.gradcam import compute_gradcam_heatmap
from ml.inference.llm_advisor import (
    analyze_uncertain_leaf,
    analyze_uncertain_soil,
    generate_hybrid_advisory,
)
from ml.inference.predict import build_inference_transform
from ml.inference.soil_advisories import get_soil_advisory

logger = logging.getLogger("krishisathi.ml.inference")

CONFIDENCE_THRESHOLD = float(os.getenv("KRISHISATHI_CONF_THRESHOLD", "0.45"))
SOIL_CONFIDENCE_THRESHOLD = float(os.getenv("KRISHISATHI_SOIL_CONF_THRESHOLD", "0.50"))

DEFAULT_CHECKPOINT = Path(
    os.getenv("KRISHISATHI_MODEL_PATH", "ml/models/mobilenetv2_best.pt")
)
SOIL_CHECKPOINT = Path(
    os.getenv("KRISHISATHI_SOIL_MODEL_PATH", "ml/models/soil_mobilenetv2_best.pt")
)
STATIC_HOME = Path(__file__).parent / "static" / "home.html"
STATIC_INDEX = Path(__file__).parent / "static" / "index.html"

app = FastAPI(
    title="KrishiSathi Disease Detection API",
    description="MobileNetV2 inference API and demo UI for crop leaf disease classification.",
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


def _render_gradcam_base64(
    model: torch.nn.Module,
    image: Image.Image,
    tensor: torch.Tensor,
    image_size: int,
) -> str:
    """Render a jet Grad-CAM overlay on the resized leaf image as base64 PNG."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    heatmap, _, _ = compute_gradcam_heatmap(model, tensor)
    heatmap_resized = (
        np.array(
            Image.fromarray((heatmap * 255).astype(np.uint8)).resize(
                (image_size, image_size), resample=Image.BILINEAR
            )
        )
        / 255.0
    )

    orig = np.array(image.convert("RGB").resize((image_size, image_size))) / 255.0
    colored_map = plt.get_cmap("jet")(heatmap_resized)[:, :, :3]
    blended = np.clip(0.58 * orig + 0.42 * colored_map, 0.0, 1.0)
    overlay_img = Image.fromarray((blended * 255).astype(np.uint8))

    buf = io.BytesIO()
    overlay_img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def predict_pil_image(
    image: Image.Image,
    checkpoint_path: Path = DEFAULT_CHECKPOINT,
    top_k: int = 3,
    include_gradcam: bool = False,
    language: str = "en",
    use_llm: bool = True,
) -> Dict[str, Any]:
    """Run disease prediction with 2-view TTA on an in-memory PIL image."""
    model, idx_to_class, image_size, device = get_model_bundle(str(checkpoint_path))
    rgb_image = image.convert("RGB")
    tf = build_inference_transform(image_size)

    # Test-Time Augmentation: original and horizontal flip preserve all lesions
    views = [
        tf(rgb_image),
        tf(rgb_image.transpose(Image.FLIP_LEFT_RIGHT)),
    ]
    batch = torch.stack(views, dim=0).to(device)

    with torch.no_grad():
        logits = model(batch)
        probs = torch.softmax(logits, dim=1).mean(dim=0)

    primary_tensor = views[0].unsqueeze(0).to(device)

    k = min(max(1, top_k), len(idx_to_class))
    top_probs, top_indices = torch.topk(probs, k=k)

    predictions: List[Dict[str, Any]] = [
        {
            "class": idx_to_class[int(idx)],
            "confidence": round(float(prob), 6),
        }
        for prob, idx in zip(top_probs.cpu(), top_indices.cpu())
    ]

    gradcam_b64: Optional[str] = None
    if include_gradcam:
        gradcam_b64 = _render_gradcam_base64(model, rgb_image, primary_tensor, image_size)

    top_class = predictions[0]["class"]
    top_conf = predictions[0]["confidence"]
    is_uncertain = top_conf < CONFIDENCE_THRESHOLD

    if is_uncertain:
        advisory = analyze_uncertain_leaf(image, language=language, use_llm=use_llm)
    else:
        advisory = generate_hybrid_advisory(
            top_class, top_conf, language=language, use_llm=use_llm
        )

    return {
        "predicted_class": top_class,
        "confidence": top_conf,
        "is_uncertain": is_uncertain,
        "top_k": predictions,
        "advisory": advisory,
        "gradcam_base64": gradcam_b64,
    }


class AskRequest(BaseModel):
    """Request body for follow-up farmer Q&A."""

    predicted_class: str = Field(..., min_length=1)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    question: str = Field(..., min_length=2, max_length=500)
    language: str = Field(default="en", pattern="^(en|hi)$")


@app.get("/", include_in_schema=False)
def home_page() -> FileResponse:
    """Serve the main KrishiSathi landing page with links to /demo and /docs."""
    if not STATIC_HOME.is_file():
        raise HTTPException(status_code=404, detail="Home page not found.")
    return FileResponse(STATIC_HOME)


@app.get("/demo", include_in_schema=False)
def demo_ui() -> FileResponse:
    """Serve the interactive KrishiSathi leaf and soil demo page."""
    if not STATIC_INDEX.is_file():
        raise HTTPException(status_code=404, detail="Demo UI not found.")
    return FileResponse(STATIC_INDEX)


@app.get("/health")
def health_check() -> Dict[str, Any]:
    """Report API health and checkpoint availability."""
    return {
        "status": "ok",
        "model_available": DEFAULT_CHECKPOINT.is_file(),
        "soil_model_available": SOIL_CHECKPOINT.is_file(),
        "checkpoint_path": str(DEFAULT_CHECKPOINT),
        "soil_checkpoint_path": str(SOIL_CHECKPOINT),
    }


def predict_soil_pil_image(
    image: Image.Image,
    checkpoint_path: Path = SOIL_CHECKPOINT,
    top_k: int = 3,
    include_gradcam: bool = False,
    language: str = "en",
    use_llm: bool = True,
) -> Dict[str, Any]:
    """Classify Indian soil type from an in-memory PIL image."""
    model, idx_to_class, image_size, device = get_model_bundle(str(checkpoint_path))
    rgb_image = image.convert("RGB")
    tf = build_inference_transform(image_size)
    views = [tf(rgb_image), tf(rgb_image.transpose(Image.FLIP_LEFT_RIGHT))]
    batch = torch.stack(views, dim=0).to(device)

    with torch.no_grad():
        probs = torch.softmax(model(batch), dim=1).mean(dim=0)

    k = min(max(1, top_k), len(idx_to_class))
    top_probs, top_indices = torch.topk(probs, k=k)
    predictions = [
        {"class": idx_to_class[int(idx)], "confidence": round(float(prob), 6)}
        for prob, idx in zip(top_probs.cpu(), top_indices.cpu())
    ]
    top_class = predictions[0]["class"]
    top_conf = predictions[0]["confidence"]
    is_uncertain = top_conf < SOIL_CONFIDENCE_THRESHOLD

    advisory = (
        analyze_uncertain_soil(rgb_image, language=language, use_llm=use_llm)
        if is_uncertain
        else get_soil_advisory(top_class, language=language)
    )

    gradcam_b64: Optional[str] = None
    if include_gradcam:
        gradcam_b64 = _render_gradcam_base64(
            model, rgb_image, views[0].unsqueeze(0).to(device), image_size
        )

    return {
        "predicted_class": top_class,
        "confidence": top_conf,
        "is_uncertain": is_uncertain,
        "top_k": predictions,
        "advisory": advisory,
        "gradcam_base64": gradcam_b64,
    }


def _decode_uploaded_image(raw_bytes: bytes) -> Image.Image:
    """Decode uploaded image bytes using PIL with OpenCV fallback."""
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    try:
        return Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        arr = np.frombuffer(raw_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if bgr is not None:
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            return Image.fromarray(rgb)
        raise HTTPException(
            status_code=400,
            detail="Unsupported or invalid image format. Please upload a JPG, PNG, or WEBP image.",
        )


@app.post("/predict-soil")
async def predict_soil_endpoint(
    file: UploadFile = File(...),
    top_k: int = Query(default=3, ge=1, le=15),
    include_gradcam: bool = Query(default=False),
    language: str = Query(default="en", pattern="^(en|hi)$"),
    use_llm: bool = Query(default=True),
) -> Dict[str, Any]:
    """Predict Indian soil type and recommended crops from an uploaded soil photo."""
    image = _decode_uploaded_image(await file.read())

    try:
        result = predict_soil_pil_image(
            image,
            checkpoint_path=SOIL_CHECKPOINT,
            top_k=top_k,
            include_gradcam=include_gradcam,
            language=language,
            use_llm=use_llm,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    logger.info("Soil prediction completed", extra={"event": "ml_prediction", "model_type": "soil", "predicted_class": result.get("predicted_class"), "confidence": result.get("confidence")})
    return {"filename": file.filename, **result}


@app.post("/predict")
async def predict_endpoint(
    file: UploadFile = File(...),
    top_k: int = Query(default=3, ge=1, le=15),
    include_gradcam: bool = Query(default=False),
    language: str = Query(default="en", pattern="^(en|hi)$"),
    use_llm: bool = Query(default=True),
) -> Dict[str, Any]:
    """Predict crop disease from an uploaded leaf image."""
    image = _decode_uploaded_image(await file.read())

    try:
        result = predict_pil_image(
            image,
            checkpoint_path=DEFAULT_CHECKPOINT,
            top_k=top_k,
            include_gradcam=include_gradcam,
            language=language,
            use_llm=use_llm,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    logger.info("Disease prediction completed", extra={"event": "ml_prediction", "model_type": "leaf_disease", "predicted_class": result.get("predicted_class"), "confidence": result.get("confidence")})
    return {"filename": file.filename, **result}


@app.post("/ask")
def ask_endpoint(payload: AskRequest) -> Dict[str, Any]:
    """Answer a farmer's follow-up question in English or Hindi."""
    return generate_hybrid_advisory(
        class_name=payload.predicted_class,
        confidence=payload.confidence,
        language=payload.language,
        use_llm=True,
        question=payload.question,
    )
