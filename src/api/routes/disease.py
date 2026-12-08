"""Crop disease detection API endpoint."""

from __future__ import annotations

import io
from typing import Any, Callable, Dict, Optional

from fastapi import APIRouter, Depends, File, Query, UploadFile
from pydantic import BaseModel, Field

from src.api.schemas import APIResponse
from src.core.exceptions import BadRequestError, ServiceUnavailableError

router = APIRouter(prefix="/disease", tags=["Disease Detection"])

SUPPORTED_IMAGE_SIGNATURES = (
    b"\xff\xd8\xff",  # JPEG
    b"\x89PNG\r\n\x1a\n",  # PNG
    b"RIFF",  # WEBP container
)


class DiseasePredictionItem(BaseModel):
    """Single predicted disease class and probability."""

    class_name: str = Field(..., alias="class")
    confidence: float = Field(..., ge=0.0, le=1.0)

    model_config = {"populate_by_name": True}


class DiseaseDetectResponse(BaseModel):
    """Response payload for leaf disease detection."""

    filename: Optional[str] = None
    predicted_class: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    is_uncertain: bool = False
    top_k: list[Dict[str, Any]]
    advisory: Dict[str, Any]
    gradcam_base64: Optional[str] = None


def _is_valid_image_bytes(raw_bytes: bytes) -> bool:
    """Validate uploaded bytes represent a supported image format."""
    if any(raw_bytes.startswith(sig) for sig in SUPPORTED_IMAGE_SIGNATURES):
        return True
    if len(raw_bytes) >= 12 and raw_bytes[4:12] in (b"ftypavif", b"ftypavis"):
        return True
    return False


def run_ml_disease_inference(
    raw_bytes: bytes,
    top_k: int,
    include_gradcam: bool,
    language: str,
) -> Dict[str, Any]:
    """Invoke the ML disease inference pipeline when runtime & checkpoint exist."""
    try:
        from PIL import Image, UnidentifiedImageError
        from ml.inference.api import DEFAULT_CHECKPOINT, predict_pil_image
    except ImportError as exc:
        raise ServiceUnavailableError(
            "ML inference dependencies are not installed in this environment.",
            details={"reason": str(exc)},
        ) from exc

    try:
        image = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise BadRequestError("Invalid or corrupted image file.") from exc

    try:
        return predict_pil_image(
            image=image,
            checkpoint_path=DEFAULT_CHECKPOINT,
            top_k=top_k,
            include_gradcam=include_gradcam,
            language=language,
            use_llm=True,
        )
    except FileNotFoundError as exc:
        raise ServiceUnavailableError(
            "Disease detection model checkpoint is not available.",
            details={"checkpoint": str(DEFAULT_CHECKPOINT)},
        ) from exc


def get_disease_detector() -> Callable[[bytes, int, bool, str], Dict[str, Any]]:
    """Dependency returning the disease inference callable."""
    return run_ml_disease_inference


@router.post(
    "/detect",
    response_model=APIResponse[DiseaseDetectResponse],
    summary="Detect crop leaf disease",
    description="Analyze an uploaded crop leaf image and return disease predictions and bilingual advisory.",
)
async def detect_disease(
    file: UploadFile = File(..., description="Crop leaf image (JPG, PNG, WEBP, or AVIF)."),
    top_k: int = Query(default=3, ge=1, le=10),
    include_gradcam: bool = Query(default=False),
    language: str = Query(default="en", pattern="^(en|hi)$"),
    detector: Callable[[bytes, int, bool, str], Dict[str, Any]] = Depends(get_disease_detector),
) -> APIResponse[DiseaseDetectResponse]:
    """Run crop leaf disease detection on an uploaded image."""
    raw_bytes = await file.read()
    if not raw_bytes:
        raise BadRequestError("Uploaded image file is empty.")
    if not _is_valid_image_bytes(raw_bytes):
        raise BadRequestError(
            "Unsupported image format. Please upload a valid JPG, PNG, WEBP, or AVIF image."
        )

    result = detector(raw_bytes, top_k, include_gradcam, language)
    response = DiseaseDetectResponse(filename=file.filename, **result)
    return APIResponse(message="Disease detection completed.", data=response)
