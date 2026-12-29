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
- 合并 `main` 触发 `.github/workflows/cd.yml`:同步代码到 `/opt/banksys`,按「构建上下文内容哈希」判断镜像是否需更新 —— 内容一致则直接复用服务器已有镜像,内容变化优先在服务器基于已有镜像做本地增量构建,仅当两者都不可用时才回退到 runner 构建 + 断点续传镜像包(带进度);最后替换 `banksys` 容器,主机端口优先 8004、占用时在 8004–8010 回退,校验 `/_stcore/health`。
- 服务器需具备:SSH 登录权限、`/opt/banksys` 可写、当前用户可执行 `docker`、安全组放行 8004–8010；**正常路径无需访问 Docker Hub / PyPI、无需跨境传大镜像**。
- Secrets:`SSH_PRIVATE_KEY`、`SSH_HOST`、`SSH_USER`。

## 目录说明

- `data/`:入库的教学数据集(源数据副本)
- `src/`:数据加载、特征口径、离线训练、评估与推理纯逻辑
- `app/`:Streamlit 入口与页面
- `artifacts/`:离线训练产物,不进 Git,由 `docker build` 阶段生成
- `standards/`:项目上下文、需求与验收标准、进度、通用规范

服务端口:8004(详见 `standards/00-project-context.md`)。

线上访问:部署服务器公网地址 + 8004 端口,例如 `http://<SSH_HOST>:8004/`。
两个页面:**数据分析**(概览统计 / 多维筛选联动 / 类别认购率 / 数值分布 / 明细预览)与**认购预测**(点选客户属性 → 输出是否会认购及概率)。
健康检查:`http://<SSH_HOST>:8004/_stcore/health` 返回 `ok` 即服务正常。

> 安全组需放行 8004–8010 才能从外部访问;若服务器只能经云梯(`up.yd.qcloud.com`)进入,则在云梯终端内用 `curl localhost:8004/_stcore/health` 验证。
