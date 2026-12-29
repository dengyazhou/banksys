"""模型评估与质量门禁。"""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

MIN_ROC_AUC = 0.75


class ModelQualityError(RuntimeError):
    """模型留出集指标未达到项目质量门槛。"""


def evaluate_model(
    model: Any,
    features: Any,
    labels: Any,
) -> dict[str, float | list[list[int]]]:
    """在留出集上计算 ROC-AUC、Precision、Recall、F1 与混淆矩阵。"""
    probabilities = model.predict_proba(features)[:, 1]
    predictions = model.predict(features)
    matrix = confusion_matrix(labels, predictions, labels=[0, 1])

    return {
        "roc_auc": float(roc_auc_score(labels, probabilities)),
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "f1": float(f1_score(labels, predictions, zero_division=0)),
        "confusion_matrix": matrix.tolist(),
    }


def assert_quality_gate(
    metrics: dict[str, float | list[list[int]]],
    min_auc: float = MIN_ROC_AUC,
) -> None:
    """未达到 AUC 门槛时抛出错误,供 CI 与命令行以非零码失败。"""
    auc = metrics["roc_auc"]
    if not isinstance(auc, (int, float, np.floating)) or float(auc) < min_auc:
        raise ModelQualityError(f"模型 ROC-AUC={auc:.4f} 低于门槛 {min_auc:.4f}")
