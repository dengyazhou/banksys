"""数据集加载与 schema 校验。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
TARGET = "subscribe"

TRAIN_COLUMNS = (
    "id",
    "age",
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "day_of_week",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "poutcome",
    "emp_var_rate",
    "cons_price_index",
    "cons_conf_index",
    "lending_rate3m",
    "nr_employed",
    "subscribe",
)
TEST_COLUMNS = TRAIN_COLUMNS[:-1]


class DataValidationError(ValueError):
    """数据文件缺失、为空或列结构与约定不符。"""


def load_csv(path: Path | str, expected_columns: tuple[str, ...]) -> pd.DataFrame:
    csv_path = Path(path)
    if not csv_path.is_file():
        raise DataValidationError(f"数据文件不存在: {csv_path}")

    try:
        df = pd.read_csv(csv_path, encoding="utf-8-sig")
    except (OSError, pd.errors.ParserError) as exc:
        raise DataValidationError(f"无法解析数据文件 {csv_path}: {exc}") from exc

    df.columns = [str(col).strip() for col in df.columns]
    actual = set(df.columns)
    expected = set(expected_columns)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise DataValidationError(f"{csv_path.name} 列结构不符: 缺失={missing}, 多余={extra}")
    if df.empty:
        raise DataValidationError(f"{csv_path.name} 为空数据集")
    return df


def load_train_data(data_dir: Path | str = DATA_DIR) -> pd.DataFrame:
    return load_csv(Path(data_dir) / "train.csv", TRAIN_COLUMNS)


def load_test_data(data_dir: Path | str = DATA_DIR) -> pd.DataFrame:
    return load_csv(Path(data_dir) / "test.csv", TEST_COLUMNS)


def get_data_summary(df: pd.DataFrame) -> dict[str, object]:
    """返回概览统计；无标签列时正例相关字段为 None。"""
    unknown_counts = {
        col: int((df[col] == "unknown").sum())
        for col in df.select_dtypes(include=["object", "string"]).columns
        if (df[col] == "unknown").any()
    }
    missing_counts = {col: int(count) for col, count in df.isna().sum().items() if count > 0}
    summary: dict[str, object] = {
        "rows": len(df),
        "columns": int(df.shape[1]),
        "missing_counts": missing_counts,
        "unknown_counts": unknown_counts,
        "positive_count": None,
        "positive_rate": None,
    }
    if TARGET in df.columns:
        positive = int((df[TARGET] == "yes").sum())
        summary["positive_count"] = positive
        summary["positive_rate"] = positive / len(df)
    return summary
