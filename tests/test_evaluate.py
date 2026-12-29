"""模型评估与质量门禁测试。"""

from __future__ import annotations

import numpy as np
import pytest

from src.evaluate import ModelQualityError, assert_quality_gate, evaluate_model


class StubModel:
    def __init__(self, probabilities, predictions):
        self._probabilities = probabilities
        self._predictions = predictions

    def predict_proba(self, _features):
        return np.array([[1 - p, p] for p in self._probabilities])

    def predict(self, _features):
        return np.array(self._predictions)


def test_evaluate_model_perfect_predictions():
    model = StubModel([0.01, 0.02, 0.99, 0.98], [0, 0, 1, 1])

    metrics = evaluate_model(model, [[0], [0], [1], [1]], [0, 0, 1, 1])

    assert metrics["roc_auc"] == pytest.approx(1.0)
    assert metrics["precision"] == pytest.approx(1.0)
    assert metrics["recall"] == pytest.approx(1.0)
    assert metrics["f1"] == pytest.approx(1.0)
    assert metrics["confusion_matrix"] == [[2, 0], [0, 2]]


def test_evaluate_model_reports_confusion_matrix_and_recall():
    model = StubModel([0.1, 0.9, 0.2, 0.2], [0, 1, 0, 0])

    metrics = evaluate_model(model, [[0], [1], [1], [0]], [0, 1, 1, 0])

    assert metrics["confusion_matrix"] == [[2, 0], [1, 1]]
    assert metrics["precision"] == pytest.approx(1.0)
    assert metrics["recall"] == pytest.approx(0.5)
    assert metrics["f1"] == pytest.approx(2 / 3)


def test_assert_quality_gate_passes_at_threshold():
    assert_quality_gate({"roc_auc": 0.75}, min_auc=0.75)


def test_assert_quality_gate_fails_below_threshold():
    with pytest.raises(ModelQualityError, match="低于门槛"):
        assert_quality_gate({"roc_auc": 0.7499}, min_auc=0.75)
