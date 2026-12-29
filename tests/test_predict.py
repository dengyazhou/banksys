"""在线推理与输入补全测试。"""

from __future__ import annotations

import pytest

from src.data import load_train_data
from src.features import (
    CATEGORICAL_FEATURES,
    MACRO_FEATURES,
    NUMERIC_FEATURES,
    InputValidationError,
    validate_prediction_input,
)
from src.predict import build_example_input, fill_macro_from_month, predict_subscription
from src.train import train_model


@pytest.fixture(scope="module")
def bundle():
    return train_model(load_train_data())


def test_fill_macro_from_month_uses_training_month_mean(bundle):
    raw = {"month": "may"}

    enriched = fill_macro_from_month(raw, bundle)

    assert set(MACRO_FEATURES).issubset(enriched)
    assert enriched["emp_var_rate"] == pytest.approx(
        float(bundle["macro_by_month"].loc["may", "emp_var_rate"])
    )


def test_fill_macro_from_month_rejects_unknown_month(bundle):
    with pytest.raises(InputValidationError, match="未知月份"):
        fill_macro_from_month({"month": "not_a_month"}, bundle)


def test_build_example_input_is_valid_for_model(bundle):
    example = build_example_input(bundle, month="jun")

    normalized = validate_prediction_input(
        example,
        bundle["category_options"],
        bundle["numeric_bounds"],
    )
    assert example["month"] == "jun"
    assert set(normalized) == set(CATEGORICAL_FEATURES + NUMERIC_FEATURES + MACRO_FEATURES)


def test_predict_subscription_returns_label_and_probability(bundle):
    payload = build_example_input(bundle, month="may")

    result = predict_subscription(bundle, payload)

    assert result["will_subscribe"] is (result["probability"] >= 0.5)
    assert result["label"] == ("会认购" if result["will_subscribe"] else "不会认购")
    assert 0.0 <= result["probability"] <= 1.0
    assert set(result["features"]) == set(bundle["feature_columns"])


def test_predict_subscription_is_deterministic(bundle):
    payload = build_example_input(bundle)

    first = predict_subscription(bundle, payload)
    second = predict_subscription(bundle, payload)

    assert first == second


def test_predict_subscription_rejects_invalid_category(bundle):
    payload = build_example_input(bundle)
    payload["contact"] = "invalid_channel"

    with pytest.raises(InputValidationError, match="contact 取值非法"):
        predict_subscription(bundle, payload)
