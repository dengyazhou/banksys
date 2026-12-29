# 01 · 需求 / 活 PRD 〔本项目活记忆 · AI 维护〕

> **作用**:这是本项目唯一的需求文档。所有新功能、缺陷、技术债都追加到这里,不要另起多个 PRD 文件。
> **更新时机**:每次有新需求、需求变更、验收标准变化时更新。

---

## 1. 需求来源

| 类型 | 来源 | 进入方式 |
|---|---|---|
| 功能需求 Feature | 用户 / 老师 / 产品 / 客户 | 写成用户故事 |
| 缺陷 Bug | 测试 / 线上日志 / 用户反馈 | 写复现步骤和期望结果 |
| 技术债 Tech Debt | 开发 / Review / CI/CD 故障 | 写影响和修复目标 |

本项目需求来源:用户指定 + 课程银行营销数据集(`train.csv` / `test.csv`)。

---

## 2. Issue 生命周期

| 阶段 | 状态 | 动作 |
|---|---|---|
| 提出 | Open | 写清场景、目标、验收标准 |
| 排期 | Backlog / Todo | 决定优先级和负责人 |
| 开发 | In Progress | 从 main 开 feature 分支 |
| 评审 | In Review | 提 PR,等待 CI 和 Review |
| 合并 | Done | PR 合并 main,自动关闭 Issue |
| 验收 | Verified | 按验收标准确认 |

**追踪规则**:分支名带 Issue 号,PR 描述写 `closes #<编号>`。

---

## 3. 用户故事模板

```text
### US-<编号> <一句话标题> · 状态: Backlog
作为 <角色>,
我想要 <能力>,
以便 <价值>。

验收标准:
- AC1: Given <前提>,When <动作>,Then <可验证结果>。
- AC2: <补充标准>

技术备注:
- <可选:约束、边界、风险>
```

---

## 4. 需求清单

### US-1 初始化项目工程化与 CI/CD · 状态: Backlog

作为 **项目开发者**,
我想要 项目具备基础工程结构、测试、CI 与 CD,
以便 后续每次开发都能自动检查并自动部署到 8004 端口。

验收标准:
- AC1: Given 项目尚无 Git 仓库,When AI 建仓并在 `main` 只放最小引导提交(.gitignore / README),Then 人类收到仓库地址并配置 `SSH_PRIVATE_KEY` / `SSH_HOST` / `SSH_USER` 三个 Secrets。
- AC2: Given Secrets 已配置且 `main` 为最新,When 开始实现功能,Then 从 `main` 切出 `feature/<issue>-<desc>` 分支,不直接 push `main`。
- AC3: Given feature 分支提 PR,When CI 运行,Then 依次通过 `ruff format --check .`、`ruff check .`、`pytest --cov --cov-fail-under=80`、模型 AUC 门禁与 `docker build -t banksys:latest .`,任一红灯即阻断合并。
- AC4: Given 本地自检全绿,When AI push 分支并发起 PR,Then AI 汇报 PR 链接与 CI 状态后停下,由人类 Review 并合并(AI 不合并、不删分支)。
- AC5: Given PR 合并到 `main`,When CD 自动执行,Then 容器内服务监听 8004、主机优先 8004(占用时在 8004–8010 回退)、`curl -fsS http://localhost:8004/_stcore/health` 返回 `ok`,且 Actions 打印最终访问地址。
- AC6: Given 任一阶段完成,When 会话结束或跨确认门,Then `standards/PROGRESS.md` 已按时间倒序更新。

技术备注:
- 遵循 `06` 六步交付流程与确认门;本地不强制安装 Docker(`05` 第 2 节)。
- 部署脚本首行 `set -e`,`docker rm -f banksys` 幂等替换自身,不删除他人容器。

### US-2 数据分析交互页面 · 状态: Backlog

作为 **银行营销分析师**,
我想要 在 Web 页面上交互式查看数据分布、筛选子集并对比认购率,
以便 快速发现影响定期存款认购的关键人群与业务规律。

验收标准:
- AC1: Given `data/train.csv` 已加载,When 打开数据分析页,Then 展示数据概览:总行数 22500、字段数 22、正例数 2952 与认购率 13.12%、缺失/`unknown` 统计。
- AC2: Given 数据概览就绪,When 查看单变量图表,Then 至少展示 `age` 分布、`job` / `marital` / `education` / `contact` / `month` / `poutcome` 各类别的样本量与认购率对比图。
- AC3: Given 页面提供筛选器,When 用户按 `job`、`marital`、`education`、`contact`、`month`、`poutcome` 等条件点选组合,Then 概览指标与图表实时联动更新,并显示当前筛选命中的样本数。
- AC4: Given 筛选结果,When 查看数值特征,Then 展示 `duration`、`campaign`、`pdays`、`previous` 与 5 个宏观经济指标(`emp_var_rate`、`cons_price_index`、`cons_conf_index`、`lending_rate3m`、`nr_employed`)的分布及按 `subscribe` 分组的对比。
- AC5: Given 页面提供明细预览,When 用户展开数据表,Then 以限制行数/分页方式展示样本记录,不因一次渲染 22500 行导致页面卡死。
- AC6: Given 数据文件缺失或列结构不符,When 页面加载,Then 给出可读的错误提示而非未捕获异常。

技术备注:
- 分析页允许展示 `duration`(历史数据描述性分析),但预测页严禁把它作为输入特征(见 US-3 / US-4)。
- 图表与统计计算封装在 `src/` 纯函数中,页面层只负责渲染,便于单测。

### US-3 离线模型训练与质量门禁 · 状态: Backlog

作为 **项目开发者 / 数据建模者**,
我想要 用 `train.csv` 离线训练并持久化一个可复用模型,且训练质量在 CI 中自动把关,
以便 在线预测服务能稳定给出有质量保证的认购判断。

验收标准:
- AC1: Given `data/train.csv` 存在且包含 22 列,When 执行 `python -m src.train`,Then 校验 schema、剔除 `id` 与 `duration`,输出 `artifacts/model.joblib`(含 Pipeline 与特征列、训练指标等元数据)。
- AC2: Given 训练数据,When 划分数据集,Then 使用分层 80/20 划分并固定 `random_state=42`,预处理(类别 one-hot、数值标准化)置于 Pipeline 内,仅用训练集拟合,杜绝测试集泄漏。
- AC3: Given 留出集评估完成,When 检查指标,Then 输出 `ROC-AUC`、`Precision`、`Recall`、`F1` 与混淆矩阵,且 `ROC-AUC >= 0.75` 才判定通过;不达标时命令以非零退出码失败。
- AC4: Given 使用相同数据与随机种子,When 重复执行 `python -m src.train`,Then 评估指标可复现(固定随机种子,不使用随机采样不确定性)。
- AC5: Given `data/test.csv` 仅有 21 列且无 `subscribe` 列,When 训练与评估运行,Then 它不会被当作标签数据使用(仅可用于批量预测示例)。
- AC6: Given CI 执行,When 运行模型门禁,Then 在干净 runner 上从入库的 `data/train.csv` 完成训练与指标校验,不依赖本地 `artifacts/`。

技术备注:
- 首版可选 LogisticRegression 作为基线,允许在后续 US 中替换/对比 HistGradientBoosting、RandomForest,但不得降低 AUC 门槛。
- 类别枚举以训练集为准,处理 `unknown` 取值不报错。

### US-4 在线点选式认购预测 · 状态: Backlog

作为 **电话营销坐席**,
我想要 通过点选客户特征就能得到"是否会认购"的预测结果,
以便 在营销沟通中快速识别高意向客户,无需理解模型细节。

验收标准:
- AC1: Given 模型已加载,When 打开认购预测页,Then 所有输入均为点选控件(下拉框/单选框/滑块),至少覆盖 `age`、`job`、`marital`、`education`、`default`、`housing`、`loan`、`contact`、`month`、`day_of_week`、`campaign`、`pdays`、`previous`、`poutcome`;无需手填文本。
- AC2: Given 用户选择 `month`,When 页面展示输入项,Then 5 个宏观经济指标按该月在 `train.csv` 的均值自动带出并展示来源说明,用户无需手工输入。
- AC3: Given 用户完成点选并点击"开始预测",When 调用 `src/predict.py`,Then 输出明确结论(`会认购` / `不会认购`)与认购概率(百分比),并附"基于历史数据建模,仅供参考"提示。
- AC4: Given 输入值均来自训练数据枚举与合法范围,When 提交预测,Then 页面正常渲染,不出现未捕获异常;`pdays` 为距上次联系天数(本数据集 0–1048,常见 999 表示此前从未联系),按训练集实际数值与边界处理。
- AC5: Given 用户未提供任何输入或数据文件/模型缺失,When 触发预测,Then 给出可读的校验/加载错误提示,页面不崩溃。
- AC6: Given 服务部署在 8004 端口,When 访问 `http://<SSH_HOST>:<最终端口>/`,Then 首页可导航到数据分析页与预测页,两个页面均可正常交互。

技术备注:
- 输入特征集合必须与 US-3 训练特征严格一致,**排除 `id` 与 `duration`**;由 `src/features.py` 统一定义,避免训练/推理口径漂移。
- 提供"填充示例客户"按钮,便于演示与验收。

---

## 5. 非功能需求

- **安全**:密钥只进 Secrets,不进 Git;页面不暴露服务器信息与内部路径。
- **可维护**:一需求一分支一 PR,PR 尽量小于 400 行;目录结构以 `00-project-context.md` 为准。
- **可测试**:核心逻辑(加载、特征、训练、评估、推理)必须有单元测试;覆盖率 ≥ 80%;测试无外部网络依赖、随机性固定种子。
- **可部署**:镜像内包含训练产物,CD 自动部署后健康检查通过;端口 8004 + 8004–8010 回退。
- **可解释与合规**:预测页明确标注结果仅供参考,不用于实际信贷/合规决策;特征口径与训练数据来源在页面上可追溯。
