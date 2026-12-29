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
.venv/bin/python -m src.train
.venv/bin/streamlit run app/main.py --server.port=8004
```

本地启动预测页前需先执行 `python -m src.train` 生成 `artifacts/model.joblib`(容器构建时会自动执行)。

## CI / CD

- PR 触发 `.github/workflows/ci.yml`:`ruff format --check .`、`ruff check .`、`pytest --cov --cov-fail-under=80`、`python -m src.train`(AUC 门禁)与 `docker build`。
- 合并 `main` 触发 `.github/workflows/cd.yml`:在 runner 构建镜像并导出 tar.gz,同步代码与镜像到 `/opt/banksys`,服务器 `docker load` 后替换 `banksys` 容器,主机端口优先 8004、占用时在 8004–8010 回退,最后校验 `/_stcore/health`。
- 服务器需具备:SSH 登录权限、`/opt/banksys` 可写、当前用户可执行 `docker`、安全组放行 8004–8010；**无需访问 Docker Hub / PyPI**(镜像在 runner 构建)。
- Secrets:`SSH_PRIVATE_KEY`、`SSH_HOST`、`SSH_USER`。

## 目录说明

- `data/`:入库的教学数据集(源数据副本)
- `src/`:数据加载、特征口径、离线训练、评估与推理纯逻辑
- `app/`:Streamlit 入口与页面
- `artifacts/`:离线训练产物,不进 Git,由 `docker build` 阶段生成
- `standards/`:项目上下文、需求与验收标准、进度、通用规范

服务端口:8004(详见 `standards/00-project-context.md`)。
