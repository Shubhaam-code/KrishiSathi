"""Unit tests for PlantVillage 70/15/15 dataset preparation and DataLoaders."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from ml.data.dataset_loader import compute_class_weights, create_split_dataloaders
from ml.data.prepare_plantvillage import (
    save_sample_grid,
    split_dataset,
    verify_image,
    write_dataset_stats,
)


def _create_dummy_dataset(root: Path, per_class: int = 20) -> None:
    for cls_name in ("healthy", "early_blight", "late_blight"):
        cls_dir = root / cls_name
        cls_dir.mkdir(parents=True, exist_ok=True)
        for idx in range(per_class):
            Image.new("RGB", (64, 64), color=(idx * 10, 100, 50)).save(
                cls_dir / f"{cls_name}_{idx}.png"
            )


def test_split_dataset_70_15_15_and_no_leakage(tmp_path: Path) -> None:
    source = tmp_path / "raw"
    splits = tmp_path / "splits"
    _create_dummy_dataset(source, per_class=20)

    stats = split_dataset(source, splits, seed=42)

    assert stats["num_classes"] == 3
    assert stats["totals"] == {"train": 42, "val": 9, "test": 9, "all": 60}

    for cls_name in ("healthy", "early_blight", "late_blight"):
        train_files = {p.name for p in (splits / "train" / cls_name).iterdir()}
        val_files = {p.name for p in (splits / "val" / cls_name).iterdir()}
        test_files = {p.name for p in (splits / "test" / cls_name).iterdir()}
        assert len(train_files) == 14
        assert len(val_files) == 3
        assert len(test_files) == 3
        assert train_files.isdisjoint(val_files)
        assert train_files.isdisjoint(test_files)
        assert val_files.isdisjoint(test_files)


def test_dataloaders_stats_and_sample_grid(tmp_path: Path) -> None:
    source = tmp_path / "raw"
    splits = tmp_path / "splits"
    _create_dummy_dataset(source, per_class=10)

    stats = split_dataset(source, splits, seed=42)
    stats_file = write_dataset_stats(stats, tmp_path / "dataset_stats.json")
    grid_file = save_sample_grid(splits, tmp_path / "sample_images.png")

    assert stats_file.is_file()
    assert grid_file.is_file()

    train_loader, val_loader, test_loader, class_to_idx = create_split_dataloaders(
        splits_dir=splits, image_size=64, batch_size=4, num_workers=0
    )
    assert len(class_to_idx) == 3
    assert len(train_loader.dataset) == 21
    assert len(val_loader.dataset) == 3
    assert len(test_loader.dataset) == 6


def test_corrupted_image_filtered_and_class_weights(tmp_path: Path) -> None:
    source = tmp_path / "raw"
    splits = tmp_path / "splits"
    _create_dummy_dataset(source, per_class=10)
    # Add extra samples to one class for imbalance + 1 corrupted file
    for idx in range(10, 20):
        Image.new("RGB", (64, 64), color=(idx * 5, 50, 50)).save(
            source / "healthy" / f"healthy_{idx}.png"
        )
    corrupt_file = source / "healthy" / "corrupt.png"
    corrupt_file.write_bytes(b"not-a-valid-image")

    assert not verify_image(corrupt_file)
    stats = split_dataset(source, splits, seed=42, verify=True)
    assert stats["per_class"]["healthy"]["total"] == 20

    weights = compute_class_weights(splits)
    assert weights.shape[0] == 3
    # Majority class ('healthy', index 1 alphabetically) should have lower weight
    assert weights[1] < weights[0]
