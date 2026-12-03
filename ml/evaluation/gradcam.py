"""Grad-CAM explainability visualization for MobileNetV2 disease predictions."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Tuple

import matplotlib
import numpy as np
import torch
from PIL import Image

from ml.evaluation.evaluate_model import load_trained_model
from ml.inference.predict import build_inference_transform

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def compute_gradcam_heatmap(
    model: torch.nn.Module,
    input_tensor: torch.Tensor,
    target_class: Optional[int] = None,
) -> Tuple[np.ndarray, int, float]:
    """Compute a normalized Grad-CAM heatmap from the last MobileNetV2 conv layer."""
    activations: list[torch.Tensor] = []
    gradients: list[torch.Tensor] = []

    target_layer = model.features[-1]
    fwd_handle = target_layer.register_forward_hook(
        lambda _m, _inp, out: activations.append(out.detach())
    )
    bwd_handle = target_layer.register_full_backward_hook(
        lambda _m, _gin, gout: gradients.append(gout[0].detach())
    )

    try:
        model.zero_grad()
        logits = model(input_tensor)
        probs = torch.softmax(logits, dim=1)
        if target_class is None:
            target_class = int(probs.argmax(dim=1).item())
        confidence = float(probs[0, target_class].item())

        logits[0, target_class].backward()
    finally:
        fwd_handle.remove()
        bwd_handle.remove()

    act = activations[0].squeeze(0)
    grad = gradients[0].squeeze(0)
    weights = grad.mean(dim=(1, 2))
    cam = torch.relu((weights[:, None, None] * act).sum(dim=0))

    cam_np = cam.cpu().numpy()
    if cam_np.max() > 0:
        cam_np = cam_np / cam_np.max()
    return cam_np, target_class, confidence


def save_gradcam_overlay(
    image_path: Path,
    checkpoint_path: Path,
    output_path: Path,
) -> Tuple[Path, str, float]:
    """Generate and save a side-by-side original + Grad-CAM overlay image."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, checkpoint = load_trained_model(checkpoint_path, device)
    idx_to_class = {idx: name for name, idx in checkpoint["class_to_idx"].items()}
    image_size = int(checkpoint.get("config", {}).get("image_size", 224))

    orig_image = Image.open(image_path).convert("RGB").resize((image_size, image_size))
    input_tensor = build_inference_transform(image_size)(orig_image).unsqueeze(0).to(device)

    heatmap, pred_idx, confidence = compute_gradcam_heatmap(model, input_tensor)
    pred_label = idx_to_class[pred_idx]

    heatmap_resized = np.array(
        Image.fromarray((heatmap * 255).astype(np.uint8)).resize(
            (image_size, image_size), resample=Image.BILINEAR
        )
    ) / 255.0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
    axes[0].imshow(orig_image)
    axes[0].set_title("Original Leaf")
    axes[0].axis("off")

    axes[1].imshow(orig_image)
    axes[1].imshow(heatmap_resized, cmap="jet", alpha=0.45)
    axes[1].set_title(f"Grad-CAM: {pred_label} ({confidence:.1%})")
    axes[1].axis("off")

    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path, pred_label, confidence


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for Grad-CAM generation."""
    parser = argparse.ArgumentParser(
        description="Generate Grad-CAM explainability overlay for a leaf image."
    )
    parser.add_argument("--image", type=Path, required=True, help="Path to leaf image.")
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path("ml/models/mobilenetv2_best.pt"),
        help="Path to trained .pt checkpoint.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ml/logs/gradcam_overlay.png"),
        help="Output PNG path.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    out_path, label, conf = save_gradcam_overlay(
        image_path=args.image,
        checkpoint_path=args.checkpoint,
        output_path=args.output,
    )
    print(f"Saved Grad-CAM overlay to {out_path} ({label}, {conf:.2%})")
