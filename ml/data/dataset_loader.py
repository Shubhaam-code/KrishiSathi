"""PyTorch DataLoader builders for prepared train/val/test splits."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def get_split_transforms(
    image_size: int = 224,
) -> Tuple[transforms.Compose, transforms.Compose]:
    """Return (train_transform, eval_transform) for PlantVillage images."""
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
    eval_transform = transforms.Compose(
        [
            transforms.Resize(int(image_size * 1.14)),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )
    return train_transform, eval_transform


def create_split_dataloaders(
    splits_dir: Path = Path("ml/data/splits"),
    image_size: int = 224,
    batch_size: int = 32,
    num_workers: int = 0,
) -> Tuple[DataLoader, DataLoader, DataLoader, Dict[str, int]]:
    """Build train, val, and test DataLoaders from prepared split folders."""
    train_tf, eval_tf = get_split_transforms(image_size=image_size)

    train_ds = datasets.ImageFolder(splits_dir / "train", transform=train_tf)
    val_ds = datasets.ImageFolder(splits_dir / "val", transform=eval_tf)
    test_ds = datasets.ImageFolder(splits_dir / "test", transform=eval_tf)

    pin_memory = torch.cuda.is_available()
    train_loader = DataLoader(
        train_ds,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=pin_memory,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin_memory,
    )
    test_loader = DataLoader(
        test_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin_memory,
    )
    return train_loader, val_loader, test_loader, train_ds.class_to_idx


def compute_class_weights(splits_dir: Path = Path("ml/data/splits")) -> torch.Tensor:
    """Compute normalized inverse-frequency class weights for CrossEntropyLoss."""
    train_ds = datasets.ImageFolder(splits_dir / "train")
    counts = torch.bincount(
        torch.tensor(train_ds.targets, dtype=torch.long),
        minlength=len(train_ds.classes),
    ).float()
    if torch.any(counts == 0):
        raise ValueError("Cannot compute class weights when a class has zero samples.")
    weights = counts.sum() / (len(train_ds.classes) * counts)
    return weights
