"""Unit tests for ml.preprocessing.image_processing."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import torch
from PIL import Image

from ml.preprocessing.image_processing import (
    build_augmentation_pipeline,
    isolate_leaf_foreground,
    load_image_rgb,
    normalize_image,
    preprocess_for_inference,
    remove_noise,
    resize_image,
    save_preprocessing_preview,
    segment_leaf_hsv,
)


def _sample_rgb_leaf() -> np.ndarray:
    img = np.zeros((120, 160, 3), dtype=np.uint8)
    # Green leaf patch in center
    img[20:100, 30:130] = (40, 160, 50)
    return img


def test_resize_denoise_and_normalize() -> None:
    rgb = _sample_rgb_leaf()
    resized = resize_image(rgb, (224, 224))
    assert resized.shape == (224, 224, 3)

    denoised = remove_noise(resized, kernel_size=5)
    assert denoised.shape == (224, 224, 3)

    with pytest.raises(ValueError):
        remove_noise(resized, kernel_size=4)

    norm = normalize_image(denoised)
    assert norm.dtype == np.float32
    assert norm.shape == (224, 224, 3)


def test_hsv_segmentation_and_inference_tensor() -> None:
    rgb = _sample_rgb_leaf()
    segmented, mask = segment_leaf_hsv(rgb)
    assert segmented.shape == rgb.shape
    assert mask.shape == rgb.shape[:2]
    assert mask.max() == 255

    tensor = preprocess_for_inference(rgb, size=(224, 224), denoise=True)
    assert isinstance(tensor, torch.Tensor)
    assert tensor.shape == (1, 3, 224, 224)
    assert tensor.dtype == torch.float32


def test_augmentation_pipeline_and_preview(tmp_path: Path) -> None:
    img_path = tmp_path / "leaf.png"
    Image.fromarray(_sample_rgb_leaf()).save(img_path)

    loaded = load_image_rgb(img_path)
    assert loaded.shape == (120, 160, 3)

    aug = build_augmentation_pipeline(image_size=224)
    out_tensor = aug(Image.open(img_path).convert("RGB"))
    assert out_tensor.shape == (3, 224, 224)

    preview_path = save_preprocessing_preview(img_path, tmp_path / "preview.png")
    assert preview_path.is_file()


def test_isolate_leaf_foreground_crops_cluttered_background() -> None:
    rgb = _sample_rgb_leaf()
    pil_img = Image.fromarray(rgb)
    isolated = isolate_leaf_foreground(pil_img)
    assert isolated.size[0] < pil_img.size[0]
    assert isolated.size[1] < pil_img.size[1]
