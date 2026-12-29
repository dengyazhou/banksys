"""数据分析纯函数：筛选、类别认购率与数值特征分布。"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import pandas as pd

from src.data import TARGET

FILTER_COLUMNS = (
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
NUMERIC_ANALYSIS_COLUMNS = (
    "age",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "emp_var_rate",
    "cons_price_index",
    "cons_conf_index",
    "lending_rate3m",
    "nr_employed",
)


def filter_data(
    df: pd.DataFrame,
    filters: Mapping[str, Sequence[object]],
) -> pd.DataFrame:
    """按多选条件过滤；空选择表示不限制该列。"""
    mask = pd.Series(True, index=df.index)
    for column, selected in filters.items():
        if column not in df.columns:
            raise ValueError(f"筛选列不存在: {column}")
        if selected:
            mask &= df[column].isin(selected)
    return df.loc[mask].copy()


def category_subscription_rate(
    df: pd.DataFrame,
    column: str,
    target: str = TARGET,
) -> pd.DataFrame:
    """按类别统计样本量、认购数与认购率，按样本量降序。"""
    if column not in df.columns or target not in df.columns:
        raise ValueError(f"缺少统计所需列: {column} / {target}")

    grouped = df.groupby(column, dropna=False)[target].agg(
        count="size",
        subscribe_yes=lambda series: int((series == "yes").sum()),
    )
    grouped["subscribe_rate"] = grouped["subscribe_yes"] / grouped["count"]
    return grouped.sort_values("count", ascending=False).reset_index()


def numeric_group_summary(
    df: pd.DataFrame,
    column: str,
    target: str = TARGET,
) -> pd.DataFrame:
    """按是否认购分组统计数值特征的 count/mean/median/std。"""
    if column not in df.columns or target not in df.columns:
        raise ValueError(f"缺少统计所需列: {column} / {target}")

    return df.groupby(target)[column].agg(["count", "mean", "median", "std"])


def histogram_by_target(
    df: pd.DataFrame,
    column: str,
    target: str = TARGET,
    bins: int = 20,
) -> pd.DataFrame:
    """将数值特征分箱后按认购标签统计频数，供柱状图展示。"""
    if column not in df.columns or target not in df.columns:
        raise ValueError(f"缺少统计所需列: {column} / {target}")
    if bins < 1:
        raise ValueError(f"分箱数必须 >= 1, 收到 {bins}")

    binned = pd.cut(df[column], bins=bins)
    result = pd.crosstab(binned.astype(str), df[target])
    for label in ("no", "yes"):
        if label not in result.columns:
            result[label] = 0
    return result[["no", "yes"]]
