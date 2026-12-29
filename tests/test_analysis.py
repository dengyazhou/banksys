"""数据分析纯函数测试。"""

from __future__ import annotations

import pandas as pd
import pytest

from src.analysis import (
    category_subscription_rate,
    filter_data,
    histogram_by_target,
    numeric_group_summary,
)
from src.data import load_train_data


@pytest.fixture(scope="module")
def sample_df():
    return pd.DataFrame(
        {
            "job": ["admin.", "admin.", "services", "services", "retired"],
            "month": ["may", "may", "jun", "jun", "may"],
            "age": [30, 40, 50, 60, 70],
            "subscribe": ["no", "yes", "no", "yes", "no"],
        }
    )


def test_filter_data_without_filters_returns_all_rows(sample_df):
    result = filter_data(sample_df, {})

    assert len(result) == len(sample_df)
    assert result is not sample_df


def test_filter_data_combines_multiple_conditions(sample_df):
    result = filter_data(sample_df, {"job": ["admin.", "services"], "month": ["may"]})

    assert list(result["age"]) == [30, 40]


def test_filter_data_rejects_unknown_column(sample_df):
    with pytest.raises(ValueError, match="筛选列不存在"):
        filter_data(sample_df, {"not_a_column": ["x"]})


def test_category_subscription_rate_calculates_counts_and_rates(sample_df):
    result = category_subscription_rate(sample_df, "job")

    assert list(result.columns) == ["job", "count", "subscribe_yes", "subscribe_rate"]
    assert list(result["job"]) == ["admin.", "services", "retired"]
    assert list(result["count"]) == [2, 2, 1]
    assert list(result["subscribe_yes"]) == [1, 1, 0]
    assert result["subscribe_rate"].tolist() == pytest.approx([0.5, 0.5, 0.0])


def test_category_subscription_rate_rejects_missing_column(sample_df):
    with pytest.raises(ValueError, match="缺少统计所需列"):
        category_subscription_rate(sample_df, "education")


def test_numeric_group_summary_by_target(sample_df):
    result = numeric_group_summary(sample_df, "age")

    assert list(result.index) == ["no", "yes"]
    assert result.loc["no", "mean"] == pytest.approx(50.0)
    assert result.loc["yes", "mean"] == pytest.approx(50.0)
    assert result.loc["no", "count"] == 3


def test_histogram_by_target_totals_match_row_count(sample_df):
    result = histogram_by_target(sample_df, "age", bins=4)

    assert list(result.columns) == ["no", "yes"]
    assert int(result.to_numpy().sum()) == len(sample_df)


def test_histogram_by_target_rejects_invalid_bins(sample_df):
    with pytest.raises(ValueError, match="分箱数必须 >= 1"):
        histogram_by_target(sample_df, "age", bins=0)


def test_analysis_functions_on_real_train_data():
    df = load_train_data()

    may = filter_data(df, {"month": ["may"]})
    assert len(may) == 7235

    rates = category_subscription_rate(df, "contact")
    assert set(rates["contact"]) == {"cellular", "telephone"}
    assert rates["subscribe_rate"].between(0, 1).all()

    hist = histogram_by_target(df, "age", bins=10)
    assert int(hist.to_numpy().sum()) == len(df)
