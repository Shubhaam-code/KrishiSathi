"""Training pipeline for crop disease detection using MobileNetV2 transfer learning."""

from __future__ import annotations

import argparse
import csv
import logging
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import ReduceLROnPlateau
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass
class TrainingConfig:
    """Configuration for MobileNetV2 disease detection training."""

    data_dir: Path
    checkpoint_dir: Path = Path("ml/models")
    log_dir: Path = Path("ml/logs")
    image_size: int = 224
    batch_size: int = 32
    epochs: int = 10
    fine_tune_epochs: int = 0
    fine_tune_layers: int = 30
    learning_rate: float = 1e-3
    fine_tune_lr: float = 1e-5
    weight_decay: float = 1e-4
    dropout: float = 0.2
    val_split: float = 0.2
    num_workers: int = 2
    seed: int = 42
    pretrained: bool = True
    use_class_weights: bool = False
    label_smoothing: float = 0.0
    checkpoint_prefix: str = "mobilenetv2"


def set_seed(seed: int) -> None:
    """Set random seeds for reproducible training."""
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def get_transforms(image_size: int) -> Tuple[transforms.Compose, transforms.Compose]:
    """Build training and validation image transforms for MobileNetV2."""
    train_transform = transforms.Compose(
        [
            transforms.RandomResizedCrop(image_size, scale=(0.8, 1.0)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )
    val_transform = transforms.Compose(
        [
            transforms.Resize(int(image_size * 1.14)),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )
    return train_transform, val_transform


def create_dataloaders(
    config: TrainingConfig,
) -> Tuple[DataLoader, DataLoader, Dict[str, int]]:
    """Create train and validation DataLoaders from directory structure.

    Supports either ``data_dir/train`` + ``data_dir/val`` subdirectories or a
    single ``data_dir/<class_name>`` layout split via ``config.val_split``.
    """
    train_tf, val_tf = get_transforms(config.image_size)
    train_dir = config.data_dir / "train"
    val_dir = config.data_dir / "val"

    if train_dir.is_dir() and val_dir.is_dir():
        train_ds = datasets.ImageFolder(train_dir, transform=train_tf)
        val_ds = datasets.ImageFolder(val_dir, transform=val_tf)
        class_to_idx = train_ds.class_to_idx
    else:
        full_train_ds = datasets.ImageFolder(config.data_dir, transform=train_tf)
        full_val_ds = datasets.ImageFolder(config.data_dir, transform=val_tf)
        class_to_idx = full_train_ds.class_to_idx

        total = len(full_train_ds)
        if total < 2:
            raise ValueError(
                f"Dataset at {config.data_dir} must contain at least 2 images."
            )

        indices = torch.randperm(
            total, generator=torch.Generator().manual_seed(config.seed)
        ).tolist()
        val_count = max(1, int(total * config.val_split))
        val_indices = indices[:val_count]
        train_indices = indices[val_count:]

        train_ds = Subset(full_train_ds, train_indices)
        val_ds = Subset(full_val_ds, val_indices)

    pin_memory = torch.cuda.is_available()
    train_loader = DataLoader(
        train_ds,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=config.num_workers,
        pin_memory=pin_memory,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=config.batch_size,
        shuffle=False,
        num_workers=config.num_workers,
        pin_memory=pin_memory,
    )
    return train_loader, val_loader, class_to_idx


def build_mobilenetv2(
    num_classes: int,
    pretrained: bool = True,
    freeze_backbone: bool = True,
    dropout: float = 0.2,
) -> nn.Module:
    """Initialize MobileNetV2 with a custom classification head."""
    weights = models.MobileNet_V2_Weights.DEFAULT if pretrained else None
    model = models.mobilenet_v2(weights=weights)

    if freeze_backbone:
        for param in model.features.parameters():
            param.requires_grad = False

    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=dropout),
        nn.Linear(in_features, num_classes),
    )
    return model


def unfreeze_top_layers(model: nn.Module, num_layers: int) -> None:
    """Unfreeze the last ``num_layers`` feature parameters for fine-tuning."""
    feature_params = list(model.features.parameters())
    for param in feature_params[-num_layers:]:
        param.requires_grad = True


def run_epoch(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
    optimizer: Optional[torch.optim.Optimizer] = None,
) -> Tuple[float, float]:
    """Run one training or validation epoch and return (avg_loss, accuracy)."""
    is_train = optimizer is not None
    model.train(mode=is_train)

    total_loss = 0.0
    correct = 0
    total_samples = 0

    with torch.set_grad_enabled(is_train):
        for images, labels in loader:
            images = images.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)

            if is_train:
                optimizer.zero_grad()

            outputs = model(images)
            loss = criterion(outputs, labels)

            if is_train:
                loss.backward()
                optimizer.step()

            batch_size = labels.size(0)
            total_loss += loss.item() * batch_size
            preds = outputs.argmax(dim=1)
            correct += (preds == labels).sum().item()
            total_samples += batch_size

    if total_samples == 0:
        raise ValueError("DataLoader produced zero samples.")

    return total_loss / total_samples, correct / total_samples


def save_checkpoint(
    path: Path,
    model: nn.Module,
    optimizer: torch.optim.Optimizer,
    epoch: int,
    val_loss: float,
    val_acc: float,
    class_to_idx: Dict[str, int],
    config: TrainingConfig,
) -> None:
    """Save model weights, optimizer state, and metadata to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    serializable_config = {
        k: str(v) if isinstance(v, Path) else v for k, v in asdict(config).items()
    }
    torch.save(
        {
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "val_loss": val_loss,
            "val_acc": val_acc,
            "class_to_idx": class_to_idx,
            "config": serializable_config,
        },
        path,
    )


def write_metrics_csv(log_path: Path, rows: List[Dict[str, object]]) -> None:
    """Write per-epoch training and validation metrics to CSV."""
    if not rows:
        return
    log_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with log_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _compute_train_class_weights(
    dataset: object, num_classes: int
) -> torch.Tensor:
    """Compute normalized inverse-frequency class weights from train dataset."""
    if isinstance(dataset, Subset):
        base_targets = dataset.dataset.targets  # type: ignore[attr-defined]
        targets = [base_targets[idx] for idx in dataset.indices]
    else:
        targets = dataset.targets  # type: ignore[attr-defined]
    counts = torch.bincount(
        torch.tensor(targets, dtype=torch.long), minlength=num_classes
    ).float()
    counts = torch.clamp(counts, min=1.0)
    return counts.sum() / (num_classes * counts)


def train_pipeline(config: TrainingConfig) -> Path:
    """Execute full transfer-learning training, validation, and checkpointing."""
    set_seed(config.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info("Using device: %s", device)

    train_loader, val_loader, class_to_idx = create_dataloaders(config)
    num_classes = len(class_to_idx)
    logger.info("Loaded %d classes: %s", num_classes, list(class_to_idx.keys()))

    model = build_mobilenetv2(
        num_classes=num_classes,
        pretrained=config.pretrained,
        freeze_backbone=True,
        dropout=config.dropout,
    ).to(device)

    weight_tensor = (
        _compute_train_class_weights(train_loader.dataset, num_classes).to(device)
        if config.use_class_weights
        else None
    )
    if weight_tensor is not None:
        logger.info("Using inverse-frequency class weights for CrossEntropyLoss")

    criterion = nn.CrossEntropyLoss(
        weight=weight_tensor,
        label_smoothing=config.label_smoothing,
    )
    best_val_acc = -1.0
    best_checkpoint_path = config.checkpoint_dir / f"{config.checkpoint_prefix}_best.pt"
    last_checkpoint_path = config.checkpoint_dir / f"{config.checkpoint_prefix}_last.pt"
    metrics_rows: List[Dict[str, object]] = []

    phases: List[Tuple[str, int, float]] = [
        ("head_training", config.epochs, config.learning_rate)
    ]
    if config.fine_tune_epochs > 0:
        phases.append(("fine_tuning", config.fine_tune_epochs, config.fine_tune_lr))

    global_epoch = 0
    for phase_name, num_epochs, lr in phases:
        if phase_name == "fine_tuning":
            logger.info(
                "Unfreezing last %d feature parameters for fine-tuning",
                config.fine_tune_layers,
            )
            unfreeze_top_layers(model, config.fine_tune_layers)

        trainable_params = [p for p in model.parameters() if p.requires_grad]
        optimizer = AdamW(trainable_params, lr=lr, weight_decay=config.weight_decay)
        scheduler = ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=2)

        for _ in range(num_epochs):
            global_epoch += 1
            train_loss, train_acc = run_epoch(
                model, train_loader, criterion, device, optimizer=optimizer
            )
            val_loss, val_acc = run_epoch(
                model, val_loader, criterion, device, optimizer=None
            )
            scheduler.step(val_loss)

            current_lr = optimizer.param_groups[0]["lr"]
            logger.info(
                "[%s] Epoch %d | train_loss=%.4f train_acc=%.4f | "
                "val_loss=%.4f val_acc=%.4f | lr=%.2e",
                phase_name,
                global_epoch,
                train_loss,
                train_acc,
                val_loss,
                val_acc,
                current_lr,
            )

            metrics_rows.append(
                {
                    "epoch": global_epoch,
                    "phase": phase_name,
                    "train_loss": round(train_loss, 6),
                    "train_acc": round(train_acc, 6),
                    "val_loss": round(val_loss, 6),
                    "val_acc": round(val_acc, 6),
                    "lr": current_lr,
                }
            )

            save_checkpoint(
                last_checkpoint_path,
                model,
                optimizer,
                global_epoch,
                val_loss,
                val_acc,
                class_to_idx,
                config,
            )

            if val_acc > best_val_acc:
                best_val_acc = val_acc
                save_checkpoint(
                    best_checkpoint_path,
                    model,
                    optimizer,
                    global_epoch,
                    val_loss,
                    val_acc,
                    class_to_idx,
                    config,
                )
                logger.info(
                    "Saved new best checkpoint (%s) with val_acc=%.4f",
                    best_checkpoint_path,
                    best_val_acc,
                )

    metrics_filename = (
        "training_metrics.csv"
        if config.checkpoint_prefix == "mobilenetv2"
        else f"{config.checkpoint_prefix}_metrics.csv"
    )
    metrics_path = config.log_dir / metrics_filename
    write_metrics_csv(metrics_path, metrics_rows)
    logger.info("Training complete. Metrics written to %s", metrics_path)
    return best_checkpoint_path


def parse_args() -> TrainingConfig:
    """Parse CLI arguments into a TrainingConfig."""
    parser = argparse.ArgumentParser(
        description="Train crop disease classifier with MobileNetV2 transfer learning."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        required=True,
        help="Path to dataset root (train/val folders or class subfolders).",
    )
    parser.add_argument(
        "--checkpoint-dir",
        type=Path,
        default=Path("ml/models"),
        help="Directory to save model checkpoints.",
    )
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=Path("ml/logs"),
        help="Directory to save training metrics CSV.",
    )
    parser.add_argument("--image-size", type=int, default=224)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--fine-tune-epochs", type=int, default=0)
    parser.add_argument("--fine-tune-layers", type=int, default=30)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--fine-tune-lr", type=float, default=1e-5)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--dropout", type=float, default=0.2)
    parser.add_argument("--val-split", type=float, default=0.2)
    parser.add_argument("--num-workers", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--no-pretrained",
        action="store_true",
        help="Disable ImageNet pretrained weights (useful for offline tests).",
    )
    parser.add_argument(
        "--use-class-weights",
        action="store_true",
        help="Use inverse-frequency class weights in CrossEntropyLoss.",
    )
    parser.add_argument("--label-smoothing", type=float, default=0.0)
    parser.add_argument(
        "--checkpoint-prefix",
        type=str,
        default="mobilenetv2",
        help="Filename prefix for saved checkpoints and metrics CSV.",
    )
    args = parser.parse_args()

    return TrainingConfig(
        data_dir=args.data_dir,
        checkpoint_dir=args.checkpoint_dir,
        log_dir=args.log_dir,
        image_size=args.image_size,
        batch_size=args.batch_size,
        epochs=args.epochs,
        fine_tune_epochs=args.fine_tune_epochs,
        fine_tune_layers=args.fine_tune_layers,
        learning_rate=args.lr,
        fine_tune_lr=args.fine_tune_lr,
        weight_decay=args.weight_decay,
        dropout=args.dropout,
        val_split=args.val_split,
        num_workers=args.num_workers,
        seed=args.seed,
        pretrained=not args.no_pretrained,
        use_class_weights=args.use_class_weights,
        label_smoothing=args.label_smoothing,
        checkpoint_prefix=args.checkpoint_prefix,
    )


if __name__ == "__main__":
    train_pipeline(parse_args())
