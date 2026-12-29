# banksys · 银行营销数据分析与定期存款认购预测系统

基于课程银行电话营销数据(`train.csv` 22500 行含标签、`test.csv` 7500 行无标签),提供:

1. **数据分析交互页面**:概览统计、分布与认购率对比、多维筛选联动。
2. **离线训练 + 在线点选预测**:离线训练模型并持久化,在线页面点选客户特征输出是否会认购及认购概率。

## 技术栈

Python 3.11 · Streamlit · pandas · scikit-learn · pytest · ruff · Docker · GitHub Actions

## 本地开发

```bash
uv python install 3.11
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
.venv/bin/ruff format --check .
.venv/bin/ruff check .
.venv/bin/pytest --cov --cov-fail-under=80
```

## 目录说明

- `data/`:入库的教学数据集(源数据副本)
- `src/`:数据加载、特征口径、离线训练、评估与推理纯逻辑
- `app/`:Streamlit 入口与页面
- `artifacts/`:离线训练产物,不进 Git,由 `docker build` 阶段生成
- `standards/`:项目上下文、需求与验收标准、进度、通用规范

服务端口:8004(详见 `standards/00-project-context.md`)。
