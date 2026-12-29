"""离线训练、持久化与质量门禁测试。"""

from __future__ import annotations

import pytest

from src.data import load_train_data
from src.evaluate import MIN_ROC_AUC, assert_quality_gate
from src.features import (
    CATEGORICAL_FEATURES,
    FEATURE_COLUMNS,
    MACRO_FEATURES,
    NUMERIC_FEATURES,
)
from src.train import ModelNotFoundError, load_model, main, save_model, train_model


@pytest.fixture(scope="module")
def trained_bundle():
    return train_model(load_train_data())


def test_train_model_passes_quality_gate_and_uses_shared_features(trained_bundle):
    metrics = trained_bundle["metrics"]

    assert_quality_gate(metrics, min_auc=MIN_ROC_AUC)
    assert metrics["roc_auc"] == pytest.approx(0.8077, abs=0.001)
    assert trained_bundle["feature_columns"] == list(FEATURE_COLUMNS)
    assert sum(sum(row) for row in metrics["confusion_matrix"]) == 4500
    assert set(trained_bundle["category_options"]) == set(CATEGORICAL_FEATURES)
    assert set(trained_bundle["numeric_bounds"]) == set(NUMERIC_FEATURES)
    assert list(trained_bundle["macro_by_month"].columns) == list(MACRO_FEATURES)
    assert len(trained_bundle["macro_by_month"]) == 10


def test_train_model_is_deterministic(trained_bundle):
    second = train_model(load_train_data())

    assert second["metrics"]["roc_auc"] == trained_bundle["metrics"]["roc_auc"]
    assert second["metrics"]["confusion_matrix"] == trained_bundle["metrics"]["confusion_matrix"]


def test_save_and_load_model_roundtrip(tmp_path, trained_bundle):
    path = tmp_path / "model.joblib"

    saved = save_model(trained_bundle, path)
    loaded = load_model(saved)

    assert saved.is_file()
    assert loaded["metrics"]["roc_auc"] == trained_bundle["metrics"]["roc_auc"]
    assert loaded["feature_columns"] == list(FEATURE_COLUMNS)


def test_load_model_missing_file_raises(tmp_path):
    with pytest.raises(ModelNotFoundError, match="模型文件不存在"):
        load_model(tmp_path / "absent.joblib")


def test_load_model_corrupted_file_raises(tmp_path):
    broken = tmp_path / "broken.joblib"
    broken.write_bytes(b"not a valid joblib archive")

    with pytest.raises(ModelNotFoundError, match="模型加载失败"):
        load_model(broken)


def test_main_saves_model_and_returns_zero(tmp_path, capsys):
    model_path = tmp_path / "model.joblib"

    exit_code = main(["--model-path", str(model_path)])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert "ROC-AUC=0.8077" in output
    assert model_path.is_file()


def test_main_fails_gate_without_writing_model(tmp_path, capsys):
    model_path = tmp_path / "model.joblib"

    exit_code = main(["--min-auc", "0.99", "--model-path", str(model_path)])
    error = capsys.readouterr().err

    assert exit_code == 1
    assert "模型质量门禁未通过" in error
    assert not model_path.exists()
