# 00 · 项目上下文 〔本项目活记忆 · AI 维护〕

> **作用**:这是项目的“身份档案”。AI 接管项目时先读这里,了解项目目标、技术栈、目录、部署取值。
> **更新时机**:架构、技术栈、目录结构、端口、部署目录、重要约束变化时更新。
> **填写方式**:把 `<...>` 替换成真实内容;用不到的行删掉。

---

## 1. 项目是什么

- **项目名称**:`banksys` · 银行营销数据分析与定期存款认购预测系统
- **一句话目标**:基于银行电话营销历史数据,提供交互式数据分析看板,并通过离线训练模型让坐席以点选方式在线预测客户是否会认购定期存款。
- **使用者/受益者**:银行营销分析师(看数据、找规律)、电话营销坐席(拨打前/拨打中评估认购倾向)、课程学员(演示完整 CI/CD 闭环)。
- **核心功能**:
  - **功能一 · 数据分析交互页面**:对训练集做概览统计、单变量分布、多维筛选联动与认购率对比。
  - **功能二 · 离线训练 + 在线认购预测**:离线训练并持久化模型;在线页面通过点选输入客户特征,输出是否认购及认购概率。
- **输入/数据**(如有):
  - 来源:`/Users/thinkingdata-yazhou/Desktop/ai_dyz/AI大模型开发拓展课/阶段三 大模型核心专题/第三章 VibeCoding/day02/数据/data/`(只读源目录,项目内复制到 `data/`)。
  - `train.csv`:22500 行 × 22 列,含标签 `subscribe`(`no` 19548 / `yes` 2952,正例率 13.12%)。
  - `test.csv`:7500 行 × 21 列,**无标签**(`id` 22501–30000),不可用于训练或离线评估。
  - 字段:`id`、`age`、`job`(12 类)、`marital`(4 类)、`education`(8 类)、`default`/`housing`/`loan`(各 3 类)、`contact`(2 类)、`month`(10 类)、`day_of_week`(5 类)、`duration`、`campaign`、`pdays`、`previous`、`poutcome`(3 类)、`emp_var_rate`、`cons_price_index`、`cons_conf_index`、`lending_rate3m`、`nr_employed`、`subscribe`。
  - 敏感性:公开教学数据,不含个人隐私与密钥;**进 Git**(原因见第 5 节与 `05` 第 7 节)。

## 2. 技术栈

| 层 | 选型 | 理由 |
|---|---|---|
| 语言/运行时 | Python 3.11 | 课程指定;本地用 `uv` 管理虚拟环境(见 `05` 第 6 节优先级) |
| Web/API 框架 | Streamlit | 数据看板与点选表单一体、纯 Python,适合快速交付 |
| 数据处理/建模 | pandas + scikit-learn + joblib | 离线训练、Pipeline 防泄漏、模型持久化与在线推理 |
| 测试 | pytest + pytest-cov | 核心逻辑纯函数化,便于单测与覆盖率门禁 |
| 格式/静态检查 | ruff(`format` + `check`,行宽 100) | `02` 标准推荐,检查快 |
| 打包/运行 | Docker | CI 构建镜像、CD 幂等替换容器,自包含模型产物 |
| CI/CD | GitHub Actions | 通用、可视化、适合教学与团队协作 |

## 3. 目录地图

```text
banksys/
├── standards/                       # AI 项目记忆与通用规范(不改 02~06)
├── data/                            # 教学数据集 train.csv / test.csv(进 Git)
├── src/                             # 核心纯逻辑
│   ├── __init__.py
│   ├── data.py                      # 数据加载与 schema 校验
│   ├── features.py                  # 特征口径、输入枚举、宏指标按月聚合
│   ├── train.py                     # 离线训练与模型持久化
│   ├── evaluate.py                  # 留出集评估与 AUC 门禁
│   └── predict.py                   # 在线推理封装
├── app/                             # Streamlit 页面
│   ├── main.py                      # 入口与页面导航
│   └── views/
│       ├── data_analysis.py         # 功能一:数据分析交互页
│       └── prediction.py            # 功能二:点选预测页
├── tests/                           # pytest 单元与集成测试
├── artifacts/                       # 离线训练产物 model.joblib(.gitignore 排除)
├── requirements.txt                 # 生产运行依赖
├── requirements-dev.txt             # 本地/CI 检查依赖
├── Dockerfile                       # 构建阶段离线训练并固化模型
├── .dockerignore
├── .gitignore
├── .github/workflows/
│   ├── ci.yml
│   └── cd.yml
└── README.md
```

> 新增目录前先更新本节,避免项目越做越散。

## 4. 质量门槛

| 类型 | 本项目标准 |
|---|---|
| 格式检查 | `ruff format --check .` |
| 静态检查 | `ruff check .` |
| 单元测试 | `pytest` |
| 覆盖率 | `>= 80%`(针对 `src/` 核心代码) |
| 构建 | `docker build -t banksys:latest .` 成功(CI 必跑,本地不强制) |
| 业务/模型指标 | 分层 80/20 留出集(`random_state=42`) `ROC-AUC >= 0.75`;CI 执行模型门禁;预测页对合法输入返回二分类结果与概率 |
| 部署健康检查 | `curl -fsS http://localhost:8004/_stcore/health` 返回 `ok` |

## 5. 不变约束

- 密钥、密码、私钥、Token **绝不写进代码或文档**,只进 GitHub Secrets / 环境变量。
- 数据集 `data/train.csv`、`data/test.csv` **进 Git**(公开教学数据,约 3.7 MB;保证 CI 干净 runner 与 Docker 构建可复现,见 `05` 第 7 节)。
- 模型产物 `artifacts/`、`__pycache__`、`.venv` **不进 Git**;模型在 `docker build` 阶段由 `python -m src.train` 生成并固化进镜像,镜像自包含,无需外置制品库。
- 预测特征**排除 `duration`**(通话时长在通话结束后才可知,用于预测会造成标签泄漏)与 `id`(纯标识);宏观经济指标由所选 `month` 从训练集按月均值自动带出,不由用户手填。
- `test.csv` 无标签,只可作为批量预测输入示例,不参与训练与评估。
- `main` 分支受保护,日常开发必须走 feature 分支 + PR;**合并由人类执行,AI 绝不自行合并**。
- CI 红灯不合并;flaky test 必须根治。

## 6. 部署/CI 占位符取值

> `guides/` 和 workflow 里的通用占位符,在本项目里的真实值只写这里。

| 占位符 | 本项目取值 | 说明 |
|---|---|---|
| `<APP>` | `banksys` | 镜像名/容器名 |
| `<DEPLOY_DIR>` | `/opt/banksys` | 服务器部署目录 |
| `<PORT>` | `8004` | 服务端口(容器内固定 8004,主机优先 8004) |
| `<PORT_MAX>` | `8010` | 主机端口被占用时在 8004–8010 区间自动回退(见 `05` 第 4 节) |
| `<PYVER>` | `3.11` | Python 版本 |
| `<HEALTHCHECK>` | `_stcore/health` | Streamlit 原生健康检查端点,返回文本 `ok` |
| `<SSH_USER>` | `deploy`(待人类确认) | 部署用户,以实际服务器为准 |
| `<SSH_HOST>` | `<待人类提供服务器公网 IP>` | 服务器地址,不写密钥 |
| `<SSH_PRIVATE_KEY>` | 仅 GitHub Secrets | 由人类在 Actions Secrets 中配置,不入 Git |
