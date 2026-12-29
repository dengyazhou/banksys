"""功能一:数据分析交互页面。"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.analysis import (
    FILTER_COLUMNS,
    NUMERIC_ANALYSIS_COLUMNS,
    category_subscription_rate,
    filter_data,
    histogram_by_target,
    numeric_group_summary,
)
from src.data import get_data_summary


def render(df: pd.DataFrame) -> None:
    st.title("银行营销数据分析")
    st.caption("数据源: data/train.csv · 标签: subscribe(是否认购定期存款)")

    summary = get_data_summary(df)
    unknown_counts = summary["unknown_counts"]
    unknown_total = sum(unknown_counts.values()) if isinstance(unknown_counts, dict) else 0
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("总样本数", summary["rows"])
    col2.metric("字段数", summary["columns"])
    col3.metric("认购客户数", summary["positive_count"])
    col4.metric("认购率", f"{summary['positive_rate']:.2%}")
    col5.metric("unknown 总数", unknown_total)
    with st.expander("缺失 / unknown 明细"):
        st.write("缺失值:", summary["missing_counts"])
        st.write("unknown 分布:", unknown_counts)

    with st.sidebar:
        st.subheader("多维筛选(可多选,不选表示不限)")
        filters = {
            column: st.multiselect(column, sorted(df[column].dropna().astype(str).unique()))
            for column in FILTER_COLUMNS
        }

    filtered = filter_data(df, filters)
    st.subheader("筛选结果")
    st.metric("命中样本数", len(filtered))
    if filtered.empty:
        st.warning("当前筛选条件无匹配样本,请放宽条件。")
        return

    st.markdown("**类别特征认购率对比**")
    category_col = st.selectbox("选择类别特征", FILTER_COLUMNS, index=0)
    rate_table = category_subscription_rate(filtered, category_col)
    st.bar_chart(rate_table.set_index(category_col)["subscribe_rate"])
    st.dataframe(rate_table, use_container_width=True, hide_index=True)

    st.markdown("**数值特征分布与分组统计**")
    numeric_col = st.selectbox("选择数值特征", NUMERIC_ANALYSIS_COLUMNS, index=0)
    hist = histogram_by_target(filtered, numeric_col, bins=20)
    st.bar_chart(hist)
    st.dataframe(numeric_group_summary(filtered, numeric_col), use_container_width=True)

    st.markdown("**样本明细预览(前 50 行)**")
    st.dataframe(filtered.head(50), use_container_width=True, hide_index=True)
    st.caption("提示: duration 仅用于历史数据分析,在线预测时不作为输入特征,避免标签泄漏。")
