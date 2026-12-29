"""离线模型训练、持久化与质量门禁。"""

from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path
from typing import Any

import joblib
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import PROJECT_ROOT, load_train_data
from src.evaluate import MIN_ROC_AUC, ModelQualityError, assert_quality_gate, evaluate_model
from src.features import (
    CATEGORICAL_FEATURES,
    FEATURE_COLUMNS,
    MACRO_FEATURES,
    NUMERIC_FEATURES,
    build_category_options,
    build_macro_by_month,
    build_numeric_bounds,
    split_features_target,
)

MODEL_PATH = PROJECT_ROOT / "artifacts" / "model.joblib"
RANDOM_STATE = 42
TEST_SIZE = 0.2


class ModelNotFoundError(FileNotFoundError):
    """模型产物不存在或无法加载。"""


def build_pipeline() -> Pipeline:
    """构建训练与推理共用的预处理 + 分类 Pipeline。"""
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), list(CATEGORICAL_FEATURES)),
            ("num", StandardScaler(), list(NUMERIC_FEATURES + MACRO_FEATURES)),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def train_model(df: Any) -> dict[str, Any]:
    """分层留出训练,返回 Pipeline、指标与推理所需元数据。"""
    features, labels = split_features_target(df)
    x_train, x_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=TEST_SIZE,
        stratify=labels,
        random_state=RANDOM_STATE,
    )
    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)
    metrics = evaluate_model(pipeline, x_test, y_test)

    return {
        "pipeline": pipeline,
        "metrics": metrics,
        "feature_columns": list(FEATURE_COLUMNS),
        "category_options": build_category_options(df),
        "numeric_bounds": build_numeric_bounds(df),
        "macro_by_month": build_macro_by_month(df),
        "sklearn_version": sklearn.__version__,
    }


def save_model(bundle: dict[str, Any], path: Path | str = MODEL_PATH) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, target)
    return target


def load_model(path: Path | str = MODEL_PATH) -> dict[str, Any]:
    model_path = Path(path)
    if not model_path.is_file():
        raise ModelNotFoundError(f"模型文件不存在: {model_path};请先运行 python -m src.train")
    try:
        return joblib.load(model_path)
    except (OSError, EOFError, ValueError, KeyError, pickle.UnpicklingError) as exc:
        raise ModelNotFoundError(f"模型加载失败: {model_path}: {exc}") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="离线训练银行认购预测模型")
    parser.add_argument("--data-dir", type=Path, default=None, help="数据目录(默认 data/)")
    parser.add_argument("--model-path", type=Path, default=MODEL_PATH, help="模型产物路径")
    parser.add_argument("--min-auc", type=float, default=MIN_ROC_AUC, help="AUC 质量门槛")
    args = parser.parse_args(argv)

    df = load_train_data(args.data_dir) if args.data_dir else load_train_data()
    bundle = train_model(df)
    metrics = bundle["metrics"]
    print(
        f"留出集指标: ROC-AUC={metrics['roc_auc']:.4f}, "
        f"Precision={metrics['precision']:.4f}, Recall={metrics['recall']:.4f}, "
        f"F1={metrics['f1']:.4f}"
    )
    print(f"混淆矩阵: {metrics['confusion_matrix']}")
    try:
        assert_quality_gate(metrics, min_auc=args.min_auc)
    except ModelQualityError as exc:
        print(f"模型质量门禁未通过: {exc}", file=sys.stderr)
        return 1

    saved = save_model(bundle, args.model_path)
    print(f"模型已保存: {saved}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
