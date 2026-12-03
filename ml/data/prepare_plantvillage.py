"""Download, split (70/15/15), and document the PlantVillage disease dataset."""

from __future__ import annotations

import argparse
import json
import logging
import random
import shutil
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


def download_plantvillage(target_dir: Path) -> Path:
    """Download PlantVillage dataset via kagglehub into ``target_dir`` if needed."""
    import kagglehub

    downloaded_path = Path(kagglehub.dataset_download("emmarex/plantdisease"))
    candidate = downloaded_path / "PlantVillage"
    if (candidate / "PlantVillage").is_dir():
        candidate = candidate / "PlantVillage"
    source = candidate if candidate.is_dir() else downloaded_path

    if target_dir.exists() and any(target_dir.iterdir()):
        logger.info("Target directory %s already populated; skipping copy.", target_dir)
        return target_dir

    target_dir.mkdir(parents=True, exist_ok=True)
    for class_dir in sorted(p for p in source.iterdir() if p.is_dir()):
        if class_dir.name == "PlantVillage":
            continue
        shutil.copytree(class_dir, target_dir / class_dir.name, dirs_exist_ok=True)
    logger.info("Copied PlantVillage dataset to %s", target_dir)
    return target_dir


def verify_image(image_path: Path) -> bool:
    """Return True if ``image_path`` can be opened and decoded as an image."""
    try:
        with Image.open(image_path) as img:
            img.verify()
        return True
    except Exception:
        return False


def _list_images(class_dir: Path, verify: bool = False) -> List[Path]:
    files = sorted(
        p
        for p in class_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )
    if not verify:
        return files
    valid = [p for p in files if verify_image(p)]
    skipped = len(files) - len(valid)
    if skipped > 0:
        logger.warning("Skipped %d corrupted images in %s", skipped, class_dir.name)
    return valid


def split_dataset(
    source_dir: Path,
    output_dir: Path,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
    verify: bool = False,
) -> Dict[str, object]:
    """Create stratified train/val/test (70/15/15) splits from ``source_dir``."""
    total_ratio = train_ratio + val_ratio + test_ratio
    if abs(total_ratio - 1.0) > 1e-6:
        raise ValueError(f"Split ratios must sum to 1.0, got {total_ratio:.4f}")

    class_dirs = sorted(
        p for p in source_dir.iterdir() if p.is_dir() and p.name != source_dir.name
    )
    if not class_dirs:
        raise ValueError(f"No class subdirectories found in {source_dir}")

    for split_name in ("train", "val", "test"):
        split_path = output_dir / split_name
        if split_path.exists():
            shutil.rmtree(split_path)
        split_path.mkdir(parents=True, exist_ok=True)

    rng = random.Random(seed)
    per_class_stats: Dict[str, Dict[str, int]] = {}
    totals = {"train": 0, "val": 0, "test": 0}

    for class_dir in class_dirs:
        images = _list_images(class_dir, verify=verify)
        if not images:
            continue
        rng.shuffle(images)

        n = len(images)
        n_train = int(n * train_ratio)
        n_val = int(n * val_ratio)
        splits: Tuple[Tuple[str, List[Path]], ...] = (
            ("train", images[:n_train]),
            ("val", images[n_train : n_train + n_val]),
            ("test", images[n_train + n_val :]),
        )

        class_counts: Dict[str, int] = {}
        for split_name, split_files in splits:
            dest_dir = output_dir / split_name / class_dir.name
            dest_dir.mkdir(parents=True, exist_ok=True)
            for src_file in split_files:
                shutil.copy2(src_file, dest_dir / src_file.name)
            class_counts[split_name] = len(split_files)
            totals[split_name] += len(split_files)

        class_counts["total"] = n
        per_class_stats[class_dir.name] = class_counts

    stats = {
        "source_dir": str(source_dir),
        "output_dir": str(output_dir),
        "seed": seed,
        "ratios": {"train": train_ratio, "val": val_ratio, "test": test_ratio},
        "num_classes": len(per_class_stats),
        "totals": {**totals, "all": sum(totals.values())},
        "per_class": per_class_stats,
    }
    return stats


def save_sample_grid(
    splits_dir: Path,
    output_path: Path,
    max_classes: int = 9,
) -> Path:
    """Save a grid of sample leaf images from the training split."""
    train_dir = splits_dir / "train"
    class_dirs = sorted(p for p in train_dir.iterdir() if p.is_dir())[:max_classes]
    if not class_dirs:
        raise ValueError(f"No class folders found in {train_dir}")

    cols = 3
    rows = (len(class_dirs) + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(10, 3.2 * rows))
    axes_flat = axes.flatten() if hasattr(axes, "flatten") else [axes]

    for idx, ax in enumerate(axes_flat):
        ax.axis("off")
        if idx >= len(class_dirs):
            continue
        imgs = _list_images(class_dirs[idx])
        if imgs:
            ax.imshow(Image.open(imgs[0]).convert("RGB"))
            ax.set_title(class_dirs[idx].name, fontsize=8)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def write_dataset_stats(stats: Dict[str, object], stats_path: Path) -> Path:
    """Write dataset split statistics to JSON."""
    stats_path.parent.mkdir(parents=True, exist_ok=True)
    stats_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats_path


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for dataset preparation."""
    parser = argparse.ArgumentParser(
        description="Prepare PlantVillage dataset with 70/15/15 train/val/test splits."
    )
    parser.add_argument(
        "--source-dir",
        type=Path,
        default=Path("ml/data/PlantVillage"),
        help="Path to raw class-organized PlantVillage directory.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("ml/data/splits"),
        help="Output directory for train/val/test splits.",
    )
    parser.add_argument(
        "--stats-path",
        type=Path,
        default=Path("ml/data/dataset_stats.json"),
        help="Path to save split statistics JSON.",
    )
    parser.add_argument(
        "--sample-grid",
        type=Path,
        default=Path("ml/logs/sample_images.png"),
        help="Path to save sample images grid PNG.",
    )
    parser.add_argument("--train-ratio", type=float, default=0.70)
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download PlantVillage via kagglehub if source-dir is missing.",
    )
    parser.add_argument(
        "--verify-images",
        action="store_true",
        help="Verify every image with PIL before splitting and skip corrupted files.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.download and not args.source_dir.is_dir():
        download_plantvillage(args.source_dir)

    dataset_stats = split_dataset(
        source_dir=args.source_dir,
        output_dir=args.output_dir,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
        seed=args.seed,
        verify=args.verify_images,
    )
    write_dataset_stats(dataset_stats, args.stats_path)
    save_sample_grid(args.output_dir, args.sample_grid)
    logger.info(
        "Split complete (%d classes): train=%d, val=%d, test=%d",
        dataset_stats["num_classes"],
        dataset_stats["totals"]["train"],
        dataset_stats["totals"]["val"],
        dataset_stats["totals"]["test"],
    )
