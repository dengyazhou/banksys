"""特征口径定义、输入枚举与宏观指标聚合（训练与推理共用）。"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

import pandas as pd

from src.data import TARGET

ID_COLUMN = "id"
DURATION_COLUMN = "duration"
EXCLUDED_COLUMNS = (ID_COLUMN, DURATION_COLUMN, TARGET)

CATEGORICAL_FEATURES = (
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "day_of_week",
    "poutcome",
)
NUMERIC_FEATURES = ("age", "campaign", "pdays", "previous")
MACRO_FEATURES = (
    "emp_var_rate",
    "cons_price_index",
    "cons_conf_index",
    "lending_rate3m",
    "nr_employed",
)
FEATURE_COLUMNS = CATEGORICAL_FEATURES + NUMERIC_FEATURES + MACRO_FEATURES


class InputValidationError(ValueError):
    """在线预测输入不符合训练集枚举或合法数值范围。"""


def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """提取建模特征与二值标签；排除 id 和 duration 防止标签泄漏。"""
    required = set(FEATURE_COLUMNS) | {TARGET}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"数据缺少必要列: {missing}")

    values = df[TARGET].dropna().unique()
    unexpected = set(values) - {"yes", "no"}
    if unexpected:
        raise ValueError(f"标签包含未知取值: {sorted(map(str, unexpected))}")

    features = df[list(FEATURE_COLUMNS)].copy()
    labels = (df[TARGET] == "yes").astype(int)
    return features, labels


def build_category_options(df: pd.DataFrame) -> dict[str, tuple[str, ...]]:
    """从训练集构建各类别特征的可选值，保证在线输入与训练一致。"""
    return {
        col: tuple(sorted(df[col].dropna().astype(str).unique())) for col in CATEGORICAL_FEATURES
    }


def build_numeric_bounds(df: pd.DataFrame) -> dict[str, tuple[int, int]]:
    """从训练集推断数值特征的最小/最大整数边界。"""
    return {col: (int(df[col].min()), int(df[col].max())) for col in NUMERIC_FEATURES}


def build_macro_by_month(df: pd.DataFrame) -> pd.DataFrame:
    """按月份聚合宏观经济指标均值，供预测页自动带出。"""
    return df.groupby("month")[list(MACRO_FEATURES)].mean().round(4)


def validate_prediction_input(
    payload: Mapping[str, object],
    category_options: Mapping[str, Sequence[str]],
    numeric_bounds: Mapping[str, tuple[int, int]],
) -> dict[str, object]:
    """校验并规范化点选输入，返回与训练特征列顺序一致的字典。"""
    missing = [col for col in FEATURE_COLUMNS if col not in payload]
    if missing:
        raise InputValidationError(f"缺少输入特征: {missing}")

    normalized: dict[str, object] = {}
    for col in CATEGORICAL_FEATURES:
        value = payload[col]
        allowed = category_options[col]
        if not isinstance(value, str) or value not in allowed:
            raise InputValidationError(f"{col} 取值非法: {value!r}; 允许值: {list(allowed)}")
        normalized[col] = value

    for col in NUMERIC_FEATURES:
        value = payload[col]
        low, high = numeric_bounds[col]
        if not _is_integer(value) or not (low <= int(value) <= high):
            raise InputValidationError(f"{col} 需为 [{low}, {high}] 内的整数, 收到: {value!r}")
        normalized[col] = int(value)

    for col in MACRO_FEATURES:
        value = payload[col]
        if not _is_finite_number(value):
            raise InputValidationError(f"{col} 需为有限数值, 收到: {value!r}")
        normalized[col] = float(value)

    return normalized


def _is_integer(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
        and float(value).is_integer()
    )


def _is_finite_number(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )
