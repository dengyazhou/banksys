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

page = st.navigation(
    [
        st.Page(lambda: data_analysis.render(df), title="数据分析", default=True),
        st.Page(lambda: prediction.render(bundle), title="认购预测"),
    ]
)
page.run()
