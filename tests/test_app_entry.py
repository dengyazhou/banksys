"""页面级回归测试:用 Streamlit AppTest 真正执行页面脚本,捕获运行时异常。

仅 curl 首页 HTTP 200 无法发现 st.navigation / st.Page 配置错误 ——
Streamlit 首页是静态外壳,脚本异常要等 WebSocket 会话建立后才暴露。
"""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.data import load_train_data
from src.train import MODEL_PATH, save_model, train_model

# AppTest.from_file 的相对路径按「调用它的文件」解析,必须用绝对路径
APP_ENTRY = Path(__file__).resolve().parent.parent / "app" / "main.py"


@pytest.fixture(scope="module", autouse=True)
def _ensure_model() -> None:
    """干净 runner 上没有 artifacts/model.joblib 时现训一份,供入口脚本加载。"""
    if not MODEL_PATH.is_file():
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        save_model(train_model(load_train_data()))


def test_app_entry_runs_without_exception() -> None:
    at = AppTest.from_file(APP_ENTRY, default_timeout=120).run()

    assert not at.exception, [str(e.value) for e in at.exception]
    assert not at.error, [str(e.value) for e in at.error]


def test_default_page_renders_analysis_title() -> None:
    at = AppTest.from_file(APP_ENTRY, default_timeout=120).run()

    assert not at.exception
    titles = [t.value for t in at.title]
    assert "银行营销数据分析" in titles


def test_navigation_declares_unique_url_paths() -> None:
    """两个 st.Page 的 url_path 必须显式且互异,否则 st.navigation 抛重复 pathname 异常。"""
    import ast

    tree = ast.parse(APP_ENTRY.read_text(encoding="utf-8"))
    paths = [
        kw.value.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "Page"
        for kw in node.keywords
        if kw.arg == "url_path" and isinstance(kw.value, ast.Constant)
    ]

    assert len(paths) == 2
    assert len(set(paths)) == 2
