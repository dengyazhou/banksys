"""数据加载与 schema 校验测试。"""

from __future__ import annotations

import pandas as pd
import pytest

from src.data import (
    DATA_DIR,
    TARGET,
    TEST_COLUMNS,
    TRAIN_COLUMNS,
    DataValidationError,
    get_data_summary,
    load_csv,
    load_test_data,
    load_train_data,
)


def test_load_train_data_has_expected_shape_and_columns():
    df = load_train_data()

    assert df.shape == (22500, 22)
    assert set(df.columns) == set(TRAIN_COLUMNS)
    assert df.isna().sum().sum() == 0


def test_load_test_data_has_no_target_column():
    df = load_test_data()

    assert df.shape == (7500, 21)
    assert set(df.columns) == set(TEST_COLUMNS)
    assert TARGET not in df.columns


def test_load_csv_missing_file_raises(tmp_path):
    with pytest.raises(DataValidationError, match="数据文件不存在"):
        load_csv(tmp_path / "missing.csv", TRAIN_COLUMNS)


def test_load_csv_column_mismatch_reports_missing_and_extra(tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"id": [1], "unexpected_col": [2]}).to_csv(path, index=False)

    with pytest.raises(DataValidationError, match="列结构不符") as exc_info:
        load_csv(path, TEST_COLUMNS)

    assert "缺失=" in str(exc_info.value)
    assert "多余=" in str(exc_info.value)


def test_load_csv_empty_file_raises(tmp_path):
    path = tmp_path / "empty.csv"
    pd.DataFrame(columns=list(TEST_COLUMNS)).to_csv(path, index=False)

    with pytest.raises(DataValidationError, match="为空数据集"):
        load_csv(path, TEST_COLUMNS)


def test_load_csv_strips_whitespace_in_headers(tmp_path):
    path = tmp_path / "spaced.csv"
    pd.DataFrame([[1] * len(TEST_COLUMNS)], columns=[f" {c} " for c in TEST_COLUMNS]).to_csv(
        path, index=False
    )

    df = load_csv(path, TEST_COLUMNS)

    assert list(df.columns) == list(TEST_COLUMNS)


def test_get_data_summary_computes_positive_rate_and_unknown_counts():
    df = load_train_data()

    summary = get_data_summary(df)

    assert summary["rows"] == 22500
    assert summary["columns"] == 22
    assert summary["positive_count"] == 2952
    assert summary["positive_rate"] == pytest.approx(2952 / 22500)
    assert summary["unknown_counts"]["default"] == 4860
    assert summary["missing_counts"] == {}


def test_get_data_summary_without_target_returns_none_positive_rate():
    summary = get_data_summary(load_test_data())

    assert summary["positive_count"] is None
    assert summary["positive_rate"] is None


def test_data_dir_exists_with_both_csv():
    assert (DATA_DIR / "train.csv").is_file()
    assert (DATA_DIR / "test.csv").is_file()
