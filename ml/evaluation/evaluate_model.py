"""CLI script to evaluate a trained MobileNetV2 disease detection checkpoint."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import List, Tuple

import numpy as np
import torch
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms

from ml.evaluation.metrics import (
    compute_classification_metrics,
    generate_evaluation_report,
    plot_confusion_matrix,
    plot_roc_curves,
)

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


def build_val_loader(
    data_dir: Path,
    image_size: int,
    batch_size: int,
    val_split: float,
    seed: int,
    num_workers: int,
) -> Tuple[DataLoader, List[str]]:
    """Reconstruct the held-out validation DataLoader matching training split."""
    val_transform = transforms.Compose(
        [
            transforms.Resize(int(image_size * 1.14)),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )

    val_subdir = data_dir / "val"
    if val_subdir.is_dir():
        val_ds = datasets.ImageFolder(val_subdir, transform=val_transform)
        class_names = val_ds.classes
    else:
        full_ds = datasets.ImageFolder(data_dir, transform=val_transform)
        class_names = full_ds.classes
        total = len(full_ds)
        indices = torch.randperm(
            total, generator=torch.Generator().manual_seed(seed)
        ).tolist()
        val_count = max(1, int(total * val_split))
        val_ds = Subset(full_ds, indices[:val_count])

    loader = DataLoader(
        val_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=torch.cuda.is_available(),
    )
    return loader, class_names


def load_trained_model(
    checkpoint_path: Path, device: torch.device
) -> Tuple[torch.nn.Module, dict]:
    """Load MobileNetV2 architecture and trained weights from checkpoint."""
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)
    class_to_idx = checkpoint["class_to_idx"]
    num_classes = len(class_to_idx)
    saved_cfg = checkpoint.get("config", {})
    dropout = float(saved_cfg.get("dropout", 0.2))

    model = models.mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = torch.nn.Sequential(
        torch.nn.Dropout(p=dropout),
        torch.nn.Linear(in_features, num_classes),
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    model.eval()
    return model, checkpoint


def run_inference(
    model: torch.nn.Module, loader: DataLoader, device: torch.device
) -> Tuple[List[int], List[int], np.ndarray]:
    """Run model inference on ``loader`` and return (y_true, y_pred, y_prob)."""
    y_true: List[int] = []
    y_pred: List[int] = []
    probs_list: List[np.ndarray] = []

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device, non_blocking=True)
            logits = model(images)
            probs = torch.softmax(logits, dim=1)
            preds = probs.argmax(dim=1)

            y_true.extend(labels.cpu().tolist())
            y_pred.extend(preds.cpu().tolist())
            probs_list.append(probs.cpu().numpy())

    y_prob = np.concatenate(probs_list, axis=0)
    return y_true, y_pred, y_prob


def evaluate_checkpoint(
    checkpoint_path: Path,
    data_dir: Path,
    output_dir: Path,
    batch_size: int = 64,
    num_workers: int = 0,
) -> None:
    """Evaluate a trained checkpoint and save reports and plots."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info("Evaluating checkpoint %s on %s", checkpoint_path, device)

    model, checkpoint = load_trained_model(checkpoint_path, device)
    saved_cfg = checkpoint.get("config", {})
    image_size = int(saved_cfg.get("image_size", 224))
    val_split = float(saved_cfg.get("val_split", 0.2))
    seed = int(saved_cfg.get("seed", 42))

    loader, class_names = build_val_loader(
        data_dir=data_dir,
        image_size=image_size,
        batch_size=batch_size,
        val_split=val_split,
        seed=seed,
        num_workers=num_workers,
    )

    y_true, y_pred, y_prob = run_inference(model, loader, device)
    metrics = compute_classification_metrics(y_true, y_pred, class_names, y_prob=y_prob)

    reports = generate_evaluation_report(
        metrics, output_dir=output_dir, model_name=checkpoint_path.stem
    )
    cm_path = plot_confusion_matrix(
        metrics["confusion_matrix"],
        class_names,
        output_path=output_dir / "confusion_matrix.png",
    )
    roc_path = plot_roc_curves(
        y_true, y_prob, class_names, output_path=output_dir / "roc_curves.png"
    )

    logger.info(
        "Accuracy=%.4f | Macro-F1=%.4f | Weighted-F1=%.4f | Macro-AUC=%s",
        metrics["accuracy"],
        metrics["macro_f1"],
        metrics["weighted_f1"],
        metrics["macro_roc_auc"],
    )
    logger.info("Saved reports: %s, %s", reports["json"], reports["markdown"])
    logger.info("Saved plots: %s, %s", cm_path, roc_path)


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for model evaluation."""
    parser = argparse.ArgumentParser(
        description="Evaluate a trained MobileNetV2 disease classification checkpoint."
    )
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path("ml/models/mobilenetv2_best.pt"),
        help="Path to trained .pt checkpoint.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("ml/data/PlantVillage"),
        help="Path to dataset root.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("ml/logs"),
        help="Directory to write evaluation reports and plots.",
    )
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--num-workers", type=int, default=0)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    evaluate_checkpoint(
        checkpoint_path=args.checkpoint,
        data_dir=args.data_dir,
        output_dir=args.output_dir,
        batch_size=args.batch_size,
        num_workers=args.num_workers,
    )
