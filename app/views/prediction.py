"""功能二:在线点选式认购预测页面。"""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from src.features import CATEGORICAL_FEATURES, MACRO_FEATURES, NUMERIC_FEATURES
from src.predict import (
    InputValidationError,
    build_example_input,
    fill_macro_from_month,
    predict_subscription,
)


def _apply_example(bundle: dict[str, Any], month: str) -> None:
    example = build_example_input(bundle, month)
    for col in (*CATEGORICAL_FEATURES, *NUMERIC_FEATURES):
        st.session_state[f"pred_{col}"] = example[col]


def render(bundle: dict[str, Any]) -> None:
    st.title("定期存款认购预测")
    st.caption("点选客户特征,模型将输出是否会认购及认购概率(基于历史数据离线训练)")

    options = bundle["category_options"]
    bounds = bundle["numeric_bounds"]
    macro_by_month = bundle["macro_by_month"]

    if st.button("填充示例客户"):
        _apply_example(bundle, str(macro_by_month.index[0]))
        st.rerun()

    with st.form("subscription_form"):
        st.subheader("客户基本信息(点选输入)")
        month = st.selectbox("month(联系月份)", list(macro_by_month.index), key="pred_month")
        macro_row = macro_by_month.loc[month]
        with st.expander("按月份自动带出的宏观经济指标(无需手填)", expanded=True):
            st.dataframe(
                pd.DataFrame({"数值": macro_row}, index=list(MACRO_FEATURES)),
                use_container_width=True,
            )

        for col in CATEGORICAL_FEATURES:
            if col == "month":
                continue
            st.selectbox(f"{col}({_label(col)})", list(options[col]), key=f"pred_{col}")

        for col in NUMERIC_FEATURES:
            low, high = bounds[col]
            st.slider(f"{col}({_label(col)})", min_value=low, max_value=high, key=f"pred_{col}")

        submitted = st.form_submit_button("开始预测", type="primary")

    if not submitted:
        return

    raw_input = {
        col: st.session_state[f"pred_{col}"] for col in (*CATEGORICAL_FEATURES, *NUMERIC_FEATURES)
    }
    try:
        enriched = fill_macro_from_month(raw_input, bundle)
        result = predict_subscription(bundle, enriched)
    except (InputValidationError, KeyError) as exc:
        st.error(f"输入校验失败: {exc}")
        return

    if result["will_subscribe"]:
        st.success(f"预测结论:{result['label']}")
    else:
        st.info(f"预测结论:{result['label']}")
    st.metric("认购概率", f"{result['probability']:.2%}")
    st.caption("本结果基于历史数据建模,仅供参考,不作为实际营销或合规决策依据。")
    with st.expander("查看用于预测的规范化特征"):
        st.json(result["features"])


def _label(column: str) -> str:
    labels = {
        "job": "职业",
        "marital": "婚姻状况",
        "education": "学历",
        "default": "是否有违约记录",
        "housing": "是否有住房贷款",
        "loan": "是否有个人贷款",
        "contact": "联系渠道",
        "month": "联系月份",
        "day_of_week": "联系星期",
        "poutcome": "上次营销结果",
        "age": "年龄",
        "campaign": "本次营销联系次数",
        "pdays": "距上次联系天数",
        "previous": "此前联系次数",
    }
    return labels.get(column, column)
