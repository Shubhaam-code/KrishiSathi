"""Unit tests for ml.evaluation.metrics."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ml.evaluation.metrics import (
    compare_models,
    compute_classification_metrics,
    generate_evaluation_report,
    plot_confusion_matrix,
    plot_roc_curves,
)


def test_compute_classification_metrics_multiclass() -> None:
    class_names = ["healthy", "blight", "rust"]
    y_true = [0, 0, 1, 1, 2, 2]
    y_pred = [0, 1, 1, 1, 2, 2]
    y_prob = np.array(
        [
            [0.9, 0.05, 0.05],
            [0.4, 0.5, 0.1],
            [0.1, 0.8, 0.1],
            [0.05, 0.9, 0.05],
            [0.05, 0.05, 0.9],
            [0.1, 0.1, 0.8],
        ]
    )

    metrics = compute_classification_metrics(y_true, y_pred, class_names, y_prob=y_prob)

    assert metrics["num_samples"] == 6
    assert metrics["num_classes"] == 3
    assert abs(metrics["accuracy"] - (5 / 6)) < 1e-5
    assert metrics["macro_roc_auc"] is not None
    assert metrics["macro_roc_auc"] > 0.9
    assert metrics["confusion_matrix"] == [[1, 1, 0], [0, 2, 0], [0, 0, 2]]
    assert set(metrics["per_class"].keys()) == set(class_names)


def test_compute_classification_metrics_binary() -> None:
    class_names = ["healthy", "diseased"]
    y_true = [0, 0, 1, 1]
    y_pred = [0, 0, 1, 1]
    y_prob = np.array([[0.9, 0.1], [0.8, 0.2], [0.1, 0.9], [0.2, 0.8]])

    metrics = compute_classification_metrics(y_true, y_pred, class_names, y_prob=y_prob)

    assert metrics["accuracy"] == 1.0
    assert metrics["macro_f1"] == 1.0
    assert metrics["macro_roc_auc"] == 1.0


def test_plots_and_reports_created(tmp_path: Path) -> None:
    class_names = ["healthy", "blight", "rust"]
    y_true = [0, 1, 2, 0, 1, 2]
    y_pred = [0, 1, 2, 0, 1, 2]
    y_prob = np.eye(3)[y_true]

    metrics = compute_classification_metrics(y_true, y_pred, class_names, y_prob=y_prob)
    cm_path = plot_confusion_matrix(
        metrics["confusion_matrix"], class_names, tmp_path / "cm.png"
    )
    roc_path = plot_roc_curves(y_true, y_prob, class_names, tmp_path / "roc.png")
    reports = generate_evaluation_report(metrics, tmp_path, model_name="test_model")

    assert cm_path.is_file()
    assert roc_path.is_file()
    assert reports["json"].is_file()
    assert reports["markdown"].is_file()

    payload = json.loads(reports["json"].read_text(encoding="utf-8"))
    assert payload["model"] == "test_model"
    assert payload["accuracy"] == 1.0


def test_compare_models_orders_by_accuracy() -> None:
    reports = {
        "baseline": {"accuracy": 0.85, "macro_f1": 0.84, "weighted_f1": 0.85},
        "mobilenetv2": {
            "accuracy": 0.958,
            "macro_f1": 0.957,
            "weighted_f1": 0.958,
            "macro_roc_auc": 0.999,
        },
    }
    ranked = compare_models(reports)
    assert [entry["model"] for entry in ranked] == ["mobilenetv2", "baseline"]
