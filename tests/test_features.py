"""特征口径、枚举与输入校验测试。"""

from __future__ import annotations

import pytest

from src.data import load_train_data
from src.features import (
    CATEGORICAL_FEATURES,
    DURATION_COLUMN,
    FEATURE_COLUMNS,
    ID_COLUMN,
    MACRO_FEATURES,
    NUMERIC_FEATURES,
    InputValidationError,
    build_category_options,
    build_macro_by_month,
    build_numeric_bounds,
    split_features_target,
    validate_prediction_input,
)


@pytest.fixture(scope="module")
def train_df():
    return load_train_data()


def test_feature_columns_exclude_id_duration_and_target():
    assert len(FEATURE_COLUMNS) == 19
    assert ID_COLUMN not in FEATURE_COLUMNS
    assert DURATION_COLUMN not in FEATURE_COLUMNS
    assert len(CATEGORICAL_FEATURES) + len(NUMERIC_FEATURES) + len(MACRO_FEATURES) == 19


def test_split_features_target_maps_subscribe_to_binary(train_df):
    features, labels = split_features_target(train_df)

    assert list(features.columns) == list(FEATURE_COLUMNS)
    assert set(labels.unique()) == {0, 1}
    assert labels.sum() == 2952
    assert len(features) == len(labels)


def test_split_features_target_rejects_missing_column(train_df):
    with pytest.raises(ValueError, match="缺少必要列"):
        split_features_target(train_df.drop(columns=["poutcome"]))


def test_split_features_target_rejects_unknown_label(train_df):
    bad = train_df.copy()
    bad.loc[0, "subscribe"] = "maybe"

    with pytest.raises(ValueError, match="未知取值"):
        split_features_target(bad)


def test_build_category_options_matches_training_enumeration(train_df):
    options = build_category_options(train_df)

    assert set(options) == set(CATEGORICAL_FEATURES)
    assert options["contact"] == ("cellular", "telephone")
    assert options["poutcome"] == ("failure", "nonexistent", "success")
    assert "unknown" in options["job"]


def test_build_numeric_bounds_uses_training_min_max(train_df):
    bounds = build_numeric_bounds(train_df)

    assert bounds["age"] == (16, 101)
    assert bounds["previous"] == (0, 6)
    assert set(bounds) == set(NUMERIC_FEATURES)


def test_build_macro_by_month_averages_macro_features(train_df):
    macro = build_macro_by_month(train_df)

    may = train_df[train_df["month"] == "may"]
    assert "may" in macro.index
    assert macro.loc["may", "emp_var_rate"] == pytest.approx(may["emp_var_rate"].mean(), abs=1e-4)
    assert set(macro.columns) == set(MACRO_FEATURES)


def _valid_payload(train_df):
    options = build_category_options(train_df)
    bounds = build_numeric_bounds(train_df)
    macro = build_macro_by_month(train_df)
    payload = {col: options[col][0] for col in CATEGORICAL_FEATURES}
    payload.update({col: bounds[col][0] for col in NUMERIC_FEATURES})
    payload.update({col: float(macro.loc["may", col]) for col in MACRO_FEATURES})
    return payload, options, bounds


def test_validate_prediction_input_normalizes_valid_payload(train_df):
    payload, options, bounds = _valid_payload(train_df)

    result = validate_prediction_input(payload, options, bounds)

    assert list(result) == list(FEATURE_COLUMNS)
    assert isinstance(result["age"], int)
    assert isinstance(result["cons_price_index"], float)


def test_validate_prediction_input_rejects_missing_feature(train_df):
    payload, options, bounds = _valid_payload(train_df)
    del payload["job"]

    with pytest.raises(InputValidationError, match="缺少输入特征"):
        validate_prediction_input(payload, options, bounds)


def test_validate_prediction_input_rejects_unknown_category(train_df):
    payload, options, bounds = _valid_payload(train_df)
    payload["contact"] = "carrier_pigeon"

    with pytest.raises(InputValidationError, match="contact 取值非法"):
        validate_prediction_input(payload, options, bounds)


def test_validate_prediction_input_rejects_out_of_range_numeric(train_df):
    payload, options, bounds = _valid_payload(train_df)
    payload["age"] = 999

    with pytest.raises(InputValidationError, match="age 需为"):
        validate_prediction_input(payload, options, bounds)


def test_validate_prediction_input_rejects_non_integer_numeric(train_df):
    payload, options, bounds = _valid_payload(train_df)
    payload["campaign"] = 1.5

    with pytest.raises(InputValidationError, match="campaign 需为"):
        validate_prediction_input(payload, options, bounds)


def test_validate_prediction_input_rejects_nan_macro(train_df):
    payload, options, bounds = _valid_payload(train_df)
    payload["lending_rate3m"] = float("nan")

    with pytest.raises(InputValidationError, match="lending_rate3m 需为有限数值"):
        validate_prediction_input(payload, options, bounds)
