"""Single-image disease prediction utility using trained MobileNetV2."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

import torch
from PIL import Image
from torchvision import transforms

from ml.evaluation.evaluate_model import IMAGENET_MEAN, IMAGENET_STD, load_trained_model


def build_inference_transform(image_size: int = 224) -> transforms.Compose:
    """Build deterministic preprocessing transform for inference."""
    return transforms.Compose(
        [
            transforms.Resize(int(image_size * 1.14)),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )


def predict_image(
    image_path: Path,
    checkpoint_path: Path = Path("ml/models/mobilenetv2_best.pt"),
    top_k: int = 3,
) -> Dict[str, Any]:
    """Predict top-k crop disease classes and confidence scores for an image."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, checkpoint = load_trained_model(checkpoint_path, device)

    class_to_idx: Dict[str, int] = checkpoint["class_to_idx"]
    idx_to_class = {idx: name for name, idx in class_to_idx.items()}
    saved_cfg = checkpoint.get("config", {})
    image_size = int(saved_cfg.get("image_size", 224))

    image = Image.open(image_path).convert("RGB")
    tensor = build_inference_transform(image_size)(image).unsqueeze(0).to(device)

    with torch.no_grad():
        logits = model(tensor)
        probs = torch.softmax(logits, dim=1).squeeze(0)

    k = min(top_k, len(idx_to_class))
    top_probs, top_indices = torch.topk(probs, k=k)

    predictions: List[Dict[str, Any]] = [
        {
            "class": idx_to_class[int(idx)],
            "confidence": round(float(prob), 6),
        }
        for prob, idx in zip(top_probs.cpu(), top_indices.cpu())
    ]

    return {
        "image": str(image_path),
        "predicted_class": predictions[0]["class"],
        "confidence": predictions[0]["confidence"],
        "top_k": predictions,
    }


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for single-image inference."""
    parser = argparse.ArgumentParser(
        description="Predict crop disease from a leaf image using trained MobileNetV2."
    )
    parser.add_argument("--image", type=Path, required=True, help="Path to leaf image.")
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path("ml/models/mobilenetv2_best.pt"),
        help="Path to trained .pt checkpoint.",
    )
    parser.add_argument("--top-k", type=int, default=3)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    result = predict_image(
        image_path=args.image, checkpoint_path=args.checkpoint, top_k=args.top_k
    )
    print(json.dumps(result, indent=2))
