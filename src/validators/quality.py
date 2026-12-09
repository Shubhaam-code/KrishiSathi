"""Input quality checks; Pillow is optional and imported only when needed."""
from __future__ import annotations
from io import BytesIO
from typing import Any
from src.validators.schemas import ImageQualityResult

class DataQualityError(ValueError):
    """Raised when a payload is structurally valid but unsuitable for analysis."""

def validate_soil_ranges(data: dict[str, Any]) -> dict[str, Any]:
    from src.validators.schemas import SoilDataInput
    return SoilDataInput.model_validate(data).model_dump()

def validate_weather_integrity(data: dict[str, Any]) -> dict[str, Any]:
    from src.validators.schemas import WeatherDataInput
    return WeatherDataInput.model_validate(data).model_dump(mode="json")

def inspect_image(image_bytes: bytes, *, min_dimension: int = 96, max_bytes: int = 12_000_000) -> ImageQualityResult:
    if not image_bytes:
        raise DataQualityError("Image is empty")
    if len(image_bytes) > max_bytes:
        raise DataQualityError(f"Image exceeds {max_bytes} bytes")
    try:
        from PIL import Image, ImageStat, UnidentifiedImageError, ImageFilter
        import math
        image = Image.open(BytesIO(image_bytes))
        image.verify()
        image = Image.open(BytesIO(image_bytes))
        image_format = image.format
        image = image.convert("RGB")
    except Exception as exc:
        raise DataQualityError("Uploaded content is not a supported image") from exc
    width, height = image.size
    if width < min_dimension or height < min_dimension:
        raise DataQualityError(f"Image must be at least {min_dimension}x{min_dimension}px")
    gray = image.convert("L")
    edges = gray.filter(ImageFilter.FIND_EDGES)
    blur_score = float(ImageStat.Stat(edges).var[0])
    brightness = float(ImageStat.Stat(gray).mean[0])
    warnings = []
    if blur_score < 12: warnings.append("Image may be blurry; retake with the leaf in focus")
    if brightness < 35: warnings.append("Image may be too dark")
    if brightness > 225: warnings.append("Image may be overexposed")
    return ImageQualityResult(valid=not warnings, width=width, height=height, format=image_format, blur_score=round(blur_score, 2), brightness=round(brightness, 2), warnings=warnings)
