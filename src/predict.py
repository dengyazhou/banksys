"""在线推理封装：输入补全、校验与预测结果。"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import pandas as pd

from src.features import (
    CATEGORICAL_FEATURES,
    MACRO_FEATURES,
    NUMERIC_FEATURES,
    InputValidationError,
    validate_prediction_input,
)

PREDICTION_THRESHOLD = 0.5


def fill_macro_from_month(
    raw_input: Mapping[str, object],
    bundle: Mapping[str, Any],
) -> dict[str, object]:
    """按所选月份从训练月均值补全 5 个宏观指标。"""
    month = raw_input.get("month")
    macro_by_month = bundle["macro_by_month"]
    if month not in macro_by_month.index:
        raise InputValidationError(f"未知月份: {month!r}; 可选: {list(macro_by_month.index)}")
    enriched = dict(raw_input)
    for col in MACRO_FEATURES:
        enriched[col] = float(macro_by_month.loc[month, col])
    return enriched


def build_example_input(bundle: Mapping[str, Any], month: str = "may") -> dict[str, object]:
    """构造一组合法示例客户输入,便于页面演示。"""
    options = bundle["category_options"]
    example: dict[str, object] = {
        "job": "admin." if "admin." in options["job"] else options["job"][0],
        "marital": "married" if "married" in options["marital"] else options["marital"][0],
        "education": (
            "university.degree"
            if "university.degree" in options["education"]
            else options["education"][0]
        ),
        "default": "no" if "no" in options["default"] else options["default"][0],
        "housing": "no" if "no" in options["housing"] else options["housing"][0],
        "loan": "no" if "no" in options["loan"] else options["loan"][0],
        "contact": "cellular" if "cellular" in options["contact"] else options["contact"][0],
        "month": month,
        "day_of_week": "mon" if "mon" in options["day_of_week"] else options["day_of_week"][0],
        "poutcome": "success" if "success" in options["poutcome"] else options["poutcome"][0],
        "age": 38,
        "campaign": 2,
        "pdays": 999,
        "previous": 1,
    }
    return fill_macro_from_month(example, bundle)


def predict_subscription(
    bundle: Mapping[str, Any],
    raw_input: Mapping[str, object],
) -> dict[str, object]:
    """校验点选输入并返回是否认购、概率与规范化特征。"""
    normalized = validate_prediction_input(
        raw_input,
        bundle["category_options"],
        bundle["numeric_bounds"],
    )
    frame = pd.DataFrame([normalized], columns=list(bundle["feature_columns"]))
    probability = float(bundle["pipeline"].predict_proba(frame)[0, 1])
    will_subscribe = probability >= PREDICTION_THRESHOLD
    return {
        "will_subscribe": will_subscribe,
        "probability": probability,
        "label": "会认购" if will_subscribe else "不会认购",
        "features": normalized,
    }


__all__ = [
    "CATEGORICAL_FEATURES",
    "NUMERIC_FEATURES",
    "PREDICTION_THRESHOLD",
    "InputValidationError",
    "build_example_input",
    "fill_macro_from_month",
    "predict_subscription",
]
