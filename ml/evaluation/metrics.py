"""Evaluation metrics, visualizations, and report generation utilities."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import matplotlib
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    auc,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
    roc_curve,
)
from sklearn.preprocessing import label_binarize

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import seaborn as sns  # noqa: E402


def compute_classification_metrics(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    class_names: Sequence[str],
    y_prob: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """Compute overall, per-class, and confusion matrix classification metrics."""
    y_true_arr = np.asarray(y_true)
    y_pred_arr = np.asarray(y_pred)
    labels = list(range(len(class_names)))

    accuracy = float(accuracy_score(y_true_arr, y_pred_arr))
    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y_true_arr, y_pred_arr, average="macro", zero_division=0
    )
    weighted_p, weighted_r, weighted_f1, _ = precision_recall_fscore_support(
        y_true_arr, y_pred_arr, average="weighted", zero_division=0
    )

    raw_report = classification_report(
        y_true_arr,
        y_pred_arr,
        labels=labels,
        target_names=list(class_names),
        output_dict=True,
        zero_division=0,
    )
    per_class = {
        name: {
            "precision": round(float(raw_report[name]["precision"]), 6),
            "recall": round(float(raw_report[name]["recall"]), 6),
            "f1_score": round(float(raw_report[name]["f1-score"]), 6),
            "support": int(raw_report[name]["support"]),
        }
        for name in class_names
    }

    cm = confusion_matrix(y_true_arr, y_pred_arr, labels=labels)

    macro_roc_auc: Optional[float] = None
    if y_prob is not None and len(class_names) >= 2:
        try:
            if len(class_names) == 2:
                macro_roc_auc = float(roc_auc_score(y_true_arr, y_prob[:, 1]))
            else:
                macro_roc_auc = float(
                    roc_auc_score(y_true_arr, y_prob, multi_class="ovr", average="macro")
                )
        except ValueError:
            macro_roc_auc = None

    return {
        "num_samples": int(len(y_true_arr)),
        "num_classes": int(len(class_names)),
        "accuracy": round(accuracy, 6),
        "macro_precision": round(float(macro_p), 6),
        "macro_recall": round(float(macro_r), 6),
        "macro_f1": round(float(macro_f1), 6),
        "weighted_precision": round(float(weighted_p), 6),
        "weighted_recall": round(float(weighted_r), 6),
        "weighted_f1": round(float(weighted_f1), 6),
        "macro_roc_auc": round(macro_roc_auc, 6) if macro_roc_auc is not None else None,
        "per_class": per_class,
        "confusion_matrix": cm.tolist(),
    }


def plot_confusion_matrix(
    cm: Sequence[Sequence[int]],
    class_names: Sequence[str],
    output_path: Path,
    normalize: bool = False,
) -> Path:
    """Save a confusion matrix heatmap to ``output_path``."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cm_arr = np.asarray(cm, dtype=float)

    if normalize:
        row_sums = cm_arr.sum(axis=1, keepdims=True)
        cm_arr = np.divide(cm_arr, row_sums, out=np.zeros_like(cm_arr), where=row_sums != 0)
        fmt = ".2f"
        title = "Normalized Confusion Matrix"
    else:
        cm_arr = cm_arr.astype(int)
        fmt = "d"
        title = "Confusion Matrix"

    fig_size = max(8, len(class_names) * 0.7)
    fig, ax = plt.subplots(figsize=(fig_size, fig_size * 0.85))
    sns.heatmap(
        cm_arr,
        annot=True,
        fmt=fmt,
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names,
        ax=ax,
    )
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    ax.set_title(title)
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def plot_roc_curves(
    y_true: Sequence[int],
    y_prob: np.ndarray,
    class_names: Sequence[str],
    output_path: Path,
) -> Path:
    """Plot One-vs-Rest ROC curves per class and macro-average ROC curve."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    y_true_arr = np.asarray(y_true)
    n_classes = len(class_names)

    fig, ax = plt.subplots(figsize=(9, 7))

    if n_classes == 2:
        fpr, tpr, _ = roc_curve(y_true_arr, y_prob[:, 1])
        roc_auc = auc(fpr, tpr)
        ax.plot(fpr, tpr, lw=2, label=f"{class_names[1]} (AUC = {roc_auc:.3f})")
    else:
        y_bin = label_binarize(y_true_arr, classes=list(range(n_classes)))
        all_fpr = np.linspace(0.0, 1.0, 200)
        mean_tpr = np.zeros_like(all_fpr)
        plotted = 0

        for idx, name in enumerate(class_names):
            if y_bin[:, idx].sum() == 0:
                continue
            fpr, tpr, _ = roc_curve(y_bin[:, idx], y_prob[:, idx])
            roc_auc = auc(fpr, tpr)
            mean_tpr += np.interp(all_fpr, fpr, tpr)
            plotted += 1
            ax.plot(fpr, tpr, lw=1.2, alpha=0.75, label=f"{name} (AUC = {roc_auc:.3f})")

        if plotted > 0:
            mean_tpr /= plotted
            macro_auc = auc(all_fpr, mean_tpr)
            ax.plot(
                all_fpr,
                mean_tpr,
                color="black",
                linestyle="--",
                lw=2.2,
                label=f"Macro-average (AUC = {macro_auc:.3f})",
            )

    ax.plot([0, 1], [0, 1], color="gray", linestyle=":", lw=1)
    ax.set_xlim([0.0, 1.0])
    ax.set_ylim([0.0, 1.05])
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("Multi-Class ROC Curves (One-vs-Rest)")
    ax.legend(loc="lower right", fontsize=7)
    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def generate_evaluation_report(
    metrics: Dict[str, Any],
    output_dir: Path,
    model_name: str = "mobilenetv2_best",
) -> Dict[str, Path]:
    """Write JSON and Markdown evaluation reports to ``output_dir``."""
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "evaluation_report.json"
    md_path = output_dir / "evaluation_report.md"

    with json_path.open("w", encoding="utf-8") as handle:
        json.dump({"model": model_name, **metrics}, handle, indent=2)

    lines: List[str] = [
        f"# Evaluation Report: `{model_name}`",
        "",
        "## Overall Metrics",
        f"- **Samples:** {metrics['num_samples']}",
        f"- **Classes:** {metrics['num_classes']}",
        f"- **Accuracy:** {metrics['accuracy']:.4%}",
        f"- **Macro Precision:** {metrics['macro_precision']:.4f}",
        f"- **Macro Recall:** {metrics['macro_recall']:.4f}",
        f"- **Macro F1:** {metrics['macro_f1']:.4f}",
        f"- **Weighted F1:** {metrics['weighted_f1']:.4f}",
    ]
    if metrics.get("macro_roc_auc") is not None:
        lines.append(f"- **Macro ROC-AUC:** {metrics['macro_roc_auc']:.4f}")

    lines.extend(
        [
            "",
            "## Per-Class Metrics",
            "| Class | Precision | Recall | F1-Score | Support |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for cls_name, cls_metrics in metrics["per_class"].items():
        lines.append(
            f"| {cls_name} | {cls_metrics['precision']:.4f} | "
            f"{cls_metrics['recall']:.4f} | {cls_metrics['f1_score']:.4f} | "
            f"{cls_metrics['support']} |"
        )

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"json": json_path, "markdown": md_path}


def compare_models(reports: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Compare multiple evaluated models sorted by accuracy descending."""
    comparison = [
        {
            "model": name,
            "accuracy": report["accuracy"],
            "macro_f1": report["macro_f1"],
            "weighted_f1": report["weighted_f1"],
            "macro_roc_auc": report.get("macro_roc_auc"),
        }
        for name, report in reports.items()
    ]
    return sorted(comparison, key=lambda item: item["accuracy"], reverse=True)
