"""Unit tests for MobileNetV2 training pipeline options."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from ml.training.train_disease_model import TrainingConfig, train_pipeline


def test_training_pipeline_with_class_weights_and_label_smoothing(
    tmp_path: Path,
) -> None:
    data_dir = tmp_path / "data"
    for cls_name, count in (("healthy", 6), ("diseased", 3)):
        cls_dir = data_dir / cls_name
        cls_dir.mkdir(parents=True, exist_ok=True)
        for idx in range(count):
            Image.new("RGB", (64, 64), color=(idx * 20, 120, 50)).save(
                cls_dir / f"img_{idx}.png"
            )

    ckpt_dir = tmp_path / "ckpt"
    log_dir = tmp_path / "logs"

    best_path = train_pipeline(
        TrainingConfig(
            data_dir=data_dir,
            checkpoint_dir=ckpt_dir,
            log_dir=log_dir,
            image_size=64,
            batch_size=4,
            epochs=1,
            fine_tune_epochs=1,
            num_workers=0,
            pretrained=False,
            use_class_weights=True,
            label_smoothing=0.1,
        )
    )

    assert best_path.is_file()
    assert (ckpt_dir / "mobilenetv2_last.pt").is_file()
    assert (log_dir / "training_metrics.csv").is_file()
