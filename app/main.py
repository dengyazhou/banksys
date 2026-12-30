"""Streamlit 入口与页面导航。"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))  # Streamlit 默认只把脚本所在目录加入 sys.path

from app.views import data_analysis, prediction
from src.data import DataValidationError, load_train_data
from src.train import ModelNotFoundError, load_model

st.set_page_config(page_title="banksys · 银行营销分析与认购预测", layout="wide")

try:
    df = load_train_data()
except DataValidationError as exc:
    st.error(f"数据加载失败: {exc}")
    st.stop()

try:
    bundle = load_model()
except ModelNotFoundError as exc:
    st.error(f"模型加载失败: {exc}")
    st.stop()


def _render_data_analysis() -> None:
    data_analysis.render(df)


def _render_prediction() -> None:
    prediction.render(bundle)


# 必须显式指定唯一 url_path:两个 callable 同名(尤其 lambda)会被推断为同一
# pathname `/<lambda>`,st.navigation 抛 StreamlitAPIException,页面整体白屏。
page = st.navigation(
    [
        st.Page(_render_data_analysis, title="数据分析", url_path="data-analysis", default=True),
        st.Page(_render_prediction, title="认购预测", url_path="prediction"),
    ]
)
page.run()
