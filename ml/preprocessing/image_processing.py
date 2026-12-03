"""Image preprocessing, HSV segmentation, and augmentation utilities."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Tuple

import cv2
import matplotlib
import numpy as np
import torch
from PIL import Image
from torchvision import transforms

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def load_image_rgb(image_path: Path) -> np.ndarray:
    """Load an image from disk as an RGB uint8 NumPy array."""
    bgr = cv2.imread(str(image_path))
    if bgr is None:
        raise FileNotFoundError(f"Could not read image at {image_path}")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def resize_image(
    image: np.ndarray, size: Tuple[int, int] = (224, 224)
) -> np.ndarray:
    """Resize an RGB image to ``(width, height)``."""
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA)


def remove_noise(image: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """Apply Gaussian blur to reduce high-frequency image noise."""
    if kernel_size % 2 == 0 or kernel_size < 1:
        raise ValueError("kernel_size must be a positive odd integer.")
    return cv2.GaussianBlur(image, (kernel_size, kernel_size), sigmaX=0)


def segment_leaf_hsv(
    image: np.ndarray,
    lower_hsv: Tuple[int, int, int] = (15, 25, 20),
    upper_hsv: Tuple[int, int, int] = (95, 255, 255),
) -> Tuple[np.ndarray, np.ndarray]:
    """Segment leaf regions using HSV color thresholding.

    Returns ``(segmented_rgb, binary_mask)``.
    """
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    mask = cv2.inRange(hsv, np.array(lower_hsv), np.array(upper_hsv))
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    segmented = cv2.bitwise_and(image, image, mask=mask)
    return segmented, mask


def isolate_leaf_foreground(
    pil_image: Image.Image,
    bg_color: Tuple[int, int, int] = (210, 210, 210),
) -> Image.Image:
    """Isolate the main leaf contour and neutralize outdoor backgrounds for inference.

    Uses a green/yellow-green HSV range, keeps only the largest connected leaf
    region so soil/shadow specks are removed, and fills the background with a
    neutral tone matching lab-captured training datasets.
    """
    rgb = np.array(pil_image.convert("RGB"))
    _, mask = segment_leaf_hsv(
        rgb, lower_hsv=(25, 35, 25), upper_hsv=(95, 255, 255)
    )

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if num_labels > 1:
        # Label 0 is background; keep only the largest foreground component
        largest_label = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        mask = np.where(labels == largest_label, np.uint8(255), np.uint8(0))

    coverage = float(np.count_nonzero(mask)) / float(mask.size)
    if coverage < 0.06 or coverage > 0.88:
        return pil_image

    ys, xs = np.where(mask > 0)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1

    pad_y = max(4, int((y1 - y0) * 0.10))
    pad_x = max(4, int((x1 - x0) * 0.10))
    y0 = max(0, y0 - pad_y)
    x0 = max(0, x0 - pad_x)
    y1 = min(rgb.shape[0], y1 + pad_y)
    x1 = min(rgb.shape[1], x1 + pad_x)

    neutral = np.full_like(rgb, bg_color, dtype=np.uint8)
    mask_3ch = mask[:, :, None] > 0
    cleaned = np.where(mask_3ch, rgb, neutral)
    cropped = cleaned[y0:y1, x0:x1]
    return Image.fromarray(cropped)


def normalize_image(
    image: np.ndarray,
    mean: Tuple[float, float, float] = IMAGENET_MEAN,
    std: Tuple[float, float, float] = IMAGENET_STD,
) -> np.ndarray:
    """Scale uint8 RGB image to [0, 1] and standardize with ImageNet stats."""
    scaled = image.astype(np.float32) / 255.0
    mean_arr = np.asarray(mean, dtype=np.float32)
    std_arr = np.asarray(std, dtype=np.float32)
    return (scaled - mean_arr) / std_arr


def preprocess_for_inference(
    image: np.ndarray,
    size: Tuple[int, int] = (224, 224),
    denoise: bool = False,
) -> torch.Tensor:
    """Run full preprocessing pipeline and return a (1, 3, H, W) tensor."""
    processed = remove_noise(image) if denoise else image
    resized = resize_image(processed, size=size)
    normalized = normalize_image(resized)
    chw = np.transpose(normalized, (2, 0, 1))
    return torch.from_numpy(chw).unsqueeze(0)


def build_augmentation_pipeline(image_size: int = 224) -> transforms.Compose:
    """Build PyTorch data augmentation pipeline for leaf disease training."""
    return transforms.Compose(
        [
            transforms.RandomResizedCrop(image_size, scale=(0.8, 1.0)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomVerticalFlip(p=0.2),
            transforms.RandomRotation(degrees=20),
            transforms.ColorJitter(
                brightness=0.2, contrast=0.2, saturation=0.2, hue=0.05
            ),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )


def save_preprocessing_preview(image_path: Path, output_path: Path) -> Path:
    """Save a 4-panel preview of original, denoised, HSV-segmented, and augmented leaf."""
    rgb = resize_image(load_image_rgb(image_path), (224, 224))
    denoised = remove_noise(rgb, kernel_size=5)
    segmented, _ = segment_leaf_hsv(denoised)

    aug_pipeline = transforms.Compose(
        [
            transforms.RandomRotation(degrees=20),
            transforms.RandomHorizontalFlip(p=1.0),
            transforms.ColorJitter(brightness=0.2, contrast=0.2),
        ]
    )
    augmented = np.array(aug_pipeline(Image.fromarray(rgb)))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.6))
    panels = [
        (rgb, "Original (224x224)"),
        (denoised, "Gaussian Denoised"),
        (segmented, "HSV Segmented"),
        (augmented, "Augmented Sample"),
    ]
    for ax, (img, title) in zip(axes, panels):
        ax.imshow(img)
        ax.set_title(title, fontsize=9)
        ax.axis("off")

    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for preprocessing preview generation."""
    parser = argparse.ArgumentParser(
        description="Preview KrishiSathi image preprocessing pipeline on a leaf image."
    )
    parser.add_argument("--image", type=Path, required=True, help="Input leaf image.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ml/logs/preprocessing_preview.png"),
        help="Output preview PNG path.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    saved = save_preprocessing_preview(args.image, args.output)
    print(f"Saved preprocessing preview to {saved}")
