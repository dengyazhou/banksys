# PROGRESS · banksys 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的“存档点”。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-12-29 · by AI)

- **阶段**:`已交付` —— `06` 六步流程**全部走完**(建仓 → 分支 → 逐模块开发 → 本地 CI 自检 → PR 人工审核合并 → CD 自动部署),线上服务已在 8004 跑起来
- **上一步完成**:yazhou 合并 PR #6(`1f4269b`);CD run `52525413028` 全绿 —— 命中「服务器本地增量构建」路径,跳过 244MB 跨境传输,**全程 2 分 47 秒**;容器 `banksys` 已起,主机端口 **8004**,`/_stcore/health` 返回 `ok`。
- **下一步 (TODO 第一条)**:等 yazhou 在浏览器打开 `http://<SSH_HOST>:8004/` 做人工验收(数据分析页 + 认购预测页);如需调整功能,走常规 feature 分支 + PR。
- **阻塞项**:
  1. **外部访问待人工确认**:本机直连 `SSH_HOST:8004` 超时、SSH 也连不上(安全组未对当前网络放行 / 需经云梯 `up.yd.qcloud.com` 访问);服务本身健康检查已在服务器本地通过。
  2. 服务器侧建议:安全组按需放行 8004–8010,便于后续人工验收与监控。

---

## 待办清单 (TODO,按优先级)

**需求确认门(当前)**
- [x] 读 `standards/README.md`、`00/01/PROGRESS`、`02~06`
- [x] 勘察银行营销数据集结构与标签分布
- [x] 填写 `standards/00-project-context.md`
- [x] 填写 `standards/01-requirements.md`(US-1~US-4,含 Given-When-Then 验收标准)
- [x] yazhou 已确认上述文档,进入第①步

**第①步 · 建仓 + 配 Secrets(✋ 确认门 1)**
- [x] `gh` 创建 GitHub 仓库 `dengyazhou/banksys`(public),`main` 仅放最小引导提交 `d9e2605`(.gitignore / 占位 README / standards/)
- [x] **✋ yazhou 已配置 `SSH_PRIVATE_KEY` / `SSH_HOST` / `SSH_USER`,`gh secret list` 核对三项存在**

**第②步 · 开 feature 分支(✋ 确认门 2)**
- [x] 从最新 `main` 切出分支 `feature/1-project-init-ci-cd`
- [x] yazhou 已确认分支名 `feature/1-project-init-ci-cd`

**第③步 · 逐模块开发(✋ 确认门 3,每模块汇报)**
- [x] 模块 1:工程骨架(`requirements*.txt`、`pyproject.toml`、`.gitignore`、README)+ 数据入库 + `src/data.py`/`src/features.py` + 22 个单测(本地门禁全绿)
- [x] 模块 2:`src/train.py`/`src/evaluate.py` + 离线训练与 AUC 门禁单测(留出集 AUC=0.8077,33 passed / 98.31%)
- [x] 模块 3:`app/views/data_analysis.py` + `src/analysis.py` + 单测(42 passed / 97.17%,8004 冒烟通过)
- [x] 模块 4:`src/predict.py` + `app/views/prediction.py` + 推理与输入校验单测(48 passed / 97.48%)
- [x] 模块 5:`Dockerfile` + `.dockerignore` + `ci.yml`/`cd.yml` + README 部署说明(YAML 校验通过)
- [x] 本地 CI 自检全绿(48 passed / 97.48% / AUC=0.8077 / ruff 双检通过)

**第④步 · 本地 CI 自检(✋ 确认门 4)**
- [x] `ruff format --check .` + `ruff check .` + `pytest --cov --cov-fail-under=80` + 模型 AUC 门禁全绿(本地不强制 docker)

**第⑤步 · 触发 PR(✋ 确认门 5)**
- [x] push `feature/1-project-init-ci-cd`,AI 发起 PR #1 并汇报 CI 全绿后停下

**第⑥步 · 人工审核 → 合并 → CD(✋ 确认门 6)**
- [x] yazhou 人工合并 PR #1,触发 CI on main 与 CD
- [x] CD 首跑失败 → 修复分支 `fix/2-cd-image-transfer` 发 PR #2,yazhou 已合并(`19292125`),CI on main 全绿
- [x] CD 复检 run `52482918225` 卡在 244MB 镜像 rsync 传输被取消 → yazhou 选定「SSH 断点续传 + 进度」,开 `fix/3-cd-resumable-image-sync` 修复并反哺 `05` 标准
- [x] PR #3 已发,CI run `52486434755` 全绿,yazhou 已合并(`08c6da9`);CD run `52486938633` 报 `--contimeout` 仅支持 daemon
- [x] PR #4 修复 `-o ConnectTimeout=30`,CI run `52487398926` 全绿,yazhou 已合并(`bd7f706`)
- [x] CD run `52487846547` 传完 244MB 镜像并 load 成功,但 Load 步骤 `script_stop` 拆坏多行函数 → 开 `fix/5-cd-skip-image-when-unchanged`(去 script_stop + 镜像 ID 相同跳过传输)
- [x] PR #5 已发,CI run `52519001284` 全绿,yazhou 已合并(`b1492a2`);CD run `52519205474` 又因慢速上传被取消
- [x] 定位「镜像 ID 比对跳过」失效根因,开 `fix/6-cd-local-build-and-content-hash`(内容哈希 + 服务器本地增量构建 + 断点续传回退)
- [x] PR #6 已发,CI run `52523726666` 全绿,yazhou 已合并(`1f4269b`)
- [x] CD run `52525413028` 全绿:命中「服务器本地增量构建」跳过镜像传输,全程 2 分 47 秒,部署到主机端口 **8004**,`/_stcore/health` 返回 `ok`

---

## 关键决策记录 (ADR)

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-12-29 | 数据集 `data/train.csv`、`data/test.csv` 复制进 Git,源目录只读 | 公开教学数据约 3.7 MB、不敏感;避免 CI 干净 runner 与 Docker 构建时 `FileNotFoundError`(`05` 第 7 节) |
| 2026-12-29 | `test.csv` 无 `subscribe` 列,离线评估改用 `train.csv` 分层 80/20 留出集(`random_state=42`) | 测试集无标签,不能用于训练或算 AUC;避免误把 21 列当 22 列 |
| 2026-12-29 | 预测特征排除 `duration` 与 `id`;宏观 5 指标按所选 `month` 从训练集均值自动带出 | `duration` 仅通话结束后可知,作输入属于标签泄漏;`id` 为纯标识;点选输入要求不让用户手填宏观数字 |
| 2026-12-29 | 模型产物 `artifacts/model.joblib` 不进 Git,在 `docker build` 阶段离线训练并固化进镜像 | 镜像自包含、无需外置制品库;符合“大文件/模型产物默认不进 Git” |
| 2026-12-29 | 健康检查端点使用 Streamlit 原生 `/_stcore/health`(返回 `ok`) | Streamlit 无自定义 `/health` 路由,避免 CD 健康检查假失败 |
| 2026-12-29 | 容器固定 8004,主机优先 8004、占用时在 8004–8010 回退 | 遵循 `05` 第 4 节端口标准与用户指定端口 8004 |
| 2026-12-29 | 本地 Python 3.11 环境优先用 `uv` 创建 | 本机无 `conda`/`python3.11`,`uv` 已安装,符合 `05` 第 6 节优先级 |
| 2026-12-29 | 模型质量门禁 `ROC-AUC >= 0.75`,首版可用 LogisticRegression 基线 | 正例率 13.12%,AUC 比准确率更能反映不平衡分类效果;首版上线后可按实测校准 |
| 2026-12-29 | 数值特征边界由训练集 min/max 自动推断,不硬编码滑块范围 | 本数据集 `age` 16–101、`pdays` 0–1048(含 999),避免 UI 与训练口径漂移 |

---

## 已知坑 (GOTCHAS)

- 本机 pytest 默认临时目录 `/var/folders/.../T/pytest-of-*` 报 `EEXIST`:沙箱文件代理对已存在的 tmp 根目录重复 mkdir 返回 EEXIST;解决:本地跑 `pytest --basetemp=/tmp/banksys-pytest`;验证:33 passed;CI 标准 runner 无此问题,ci.yml 仍用普通 `pytest`。
- `joblib.load` 加载损坏文件可能抛 `KeyError`/`EOFError` 而非 `UnpicklingError`:`src/train.py::load_model` 已统一捕获并转为 `ModelNotFoundError`;验证:`test_load_model_corrupted_file_raises` 通过。
- CD 首跑(run `52481691604`)远端 `docker build` 报 `registry-1.docker.io ... connection refused`,服务器无法直连 Docker Hub:根因是服务器外网镜像源不可达;解决:改在 CI runner 构建镜像并 `docker save | gzip`,rsync 到 `/opt/banksys` 后 `docker load -i`,同步反哺 `05` 第 4/7 节;验证:待 PR #2 合并后 CD 复检。
- SSH 登录横幅打印 `up.yd.qcloud.com` 微信扫码二维码:仅为服务器登录提示,`ssh`/`rsync` 实测成功,不是 auth 失败;勿误判为密钥问题。
- CD 复检(run `52482918225`)在 `rsync` 传 244MB `banksys-image.tar.gz` 时静默卡 18 分钟、被人工取消:前两次连接(项目同步)正常,第三次大文件单流 SSH 吞吐不足;后续需 `--partial --info=progress2` 可见进度并支持断点续传,或改用国内镜像仓库 pull。
- rsync 3.5.2 报 `The --contimeout option may only be used when connecting to an rsync daemon`(CD run `52486938633`):`--contimeout` 只适用于 `rsync://` daemon,SSH remote shell 需用 `-e "ssh -o ConnectTimeout=30"`;验证:`fix/4` 本地自检 + PR CI 检查。
- `appleboy/ssh-action@v1.0.3` 的 `script_stop: true` 在 `scriptCommands()` 里按 `\n` 拆分脚本并逐行插入 exit code 检查:多行 shell 函数(如 `port_in_use() { ... }`)被拆坏,表现为 `docker load` 输出 `Loaded image` 后整体 exit 1(CD run `52487846547`);解决:去掉该选项、脚本首行 `set -e`,复杂判断单行化。
- 跨境 SSH 单流实际吞吐约 0.02–0.08 MB/s,244MB 镜像耗时约 3 小时:CD 增加 runner/服务器镜像 ID 比对,相同则跳过传输,避免每次部署重传。
- 「镜像 ID 比对」跳过逻辑从未生效:CI runner 是干净环境,每次 `docker build` 的镜像 config 含 `created` 时间戳 → 镜像 ID 必变(CD run `52519205474` 再次触发上传被取消);改为构建上下文内容哈希比对 + 服务器本地增量构建(`ARG BASE_IMAGE`),runner 传镜像仅作回退。验证:CD run `52525413028` 命中本地增量构建路径,244MB 传输完全跳过,CD 从约 3 小时降到 2 分 47 秒。
- 内容哈希与镜像 ID 都会随 runner 重新构建而变化,不能用它们判断「服务器已有镜像可用」:可靠做法是让服务器基于自己的已有镜像本地增量构建(`docker build --build-arg BASE_IMAGE=banksys:latest`),仅在缺镜像或构建失败时才回退跨境传包。
- 本机无法直连部署服务器(`curl http://<SSH_HOST>:8004` 与 `ssh -p 26662` 均超时):服务器安全组未对当前网络放行,需经云梯(`up.yd.qcloud.com`)访问;线上可用性以 CD 内 `curl localhost:${PORT}/_stcore/health` 返回 `ok` 为准,不要因为本地连不上就判定部署失败。

---

## 里程碑 (DONE)

- [x] 2026-12-29 读完全部规范并完成数据集勘察(train 22500×22 / test 7500×21 无标签 / 正例率 13.12%)。
- [x] 2026-12-29 填好 `standards/00-project-context.md` 与 `standards/01-requirements.md`,列出第一批 TODO,停在需求确认门。
- [x] 2026-12-29 建仓 `dengyazhou/banksys`,`main` 引导提交 `d9e2605` 已推送,停在 Secrets 确认门。
- [x] 2026-12-29 Secrets 三项核对通过;切出 `feature/1-project-init-ci-cd`,停在分支确认门。
- [x] 2026-12-29 模块 1 完成:22 个单测全过,覆盖率 97.96%,ruff 双检通过;数据入库与特征口径统一,排除 `duration`/`id`。
- [x] 2026-12-29 模块 2 完成:LogisticRegression(balanced) 留出集 AUC=0.8077 / F1=0.4874,质量门禁 0.75;33 passed / 98.31%。
- [x] 2026-12-29 模块 3 完成:数据分析页(概览/筛选/类别认购率/数值分布/明细预览),42 passed / 97.17%;8004 健康检查 `ok`。
- [x] 2026-12-29 模块 4 完成:点选预测页(月均值自动带出宏观指标、示例客户、概率与结论、免责提示),48 passed / 97.48%。
- [x] 2026-12-29 模块 5 完成:Dockerfile(build 阶段离线训练固化模型)、CI/CD workflows;本地 CI 自检全绿,停在确认门 4。
- [x] 2026-12-29 PR #1 已发,云端 CI run 52481250561 全绿(含 docker build),停在确认门 5 等人工 Review/合并。
- [x] 2026-12-29 PR #1 合并;CD 首跑失败已定位根因并开 `fix/2-cd-image-transfer` 修复,按故障反哺更新 `05` 标准。
- [x] 2026-12-29 PR #2 已发,CI run 52482592807 全绿,停在确认门 5 等人工合并触发 CD 复检。
- [x] 2026-12-29 PR #2 合并(`19292125`),CI on main 全绿;CD 复检卡在 244MB 镜像传输被人工取消,已记录根因待定方案。
- [x] 2026-12-29 yazhou 选定「SSH 断点续传 + 进度」,`fix/3-cd-resumable-image-sync` 发 PR #3,CI run `52486434755` 全绿,停在确认门 5。
- [x] 2026-12-29 PR #3 合并(`08c6da9`),CD run `52486938633` 因 `--contimeout` 参数错误快速失败,已开 `fix/4-cd-rsync-ssh-options` 修复并反哺 `05` 标准。
- [x] 2026-12-29 PR #4 已发,CI run `52487398926` 全绿,停在确认门 5。
- [x] 2026-12-29 PR #4 合并(`bd7f706`),CD 镜像传完并 load 成功但部署脚本被 `script_stop` 拆坏;开 `fix/5-cd-skip-image-when-unchanged` 修复并反哺 `05` 标准。
- [x] 2026-12-29 PR #5 已发,CI run `52519001284` 全绿,停在确认门 5。
- [x] 2026-12-29 PR #5 合并(`b1492a2`),CD 上传慢问题定位为镜像 ID 比对失效,开 `fix/6-cd-local-build-and-content-hash` 优化并反哺 `05` 标准与 README。
- [x] 2026-12-29 PR #6 已发(内容哈希 + 服务器本地增量构建 + 断点续传回退),CI run `52523726666` 全绿,停在确认门 5。
- [x] 2026-12-29 PR #6 合并(`1f4269b`),**CD run `52525413028` 全绿**:跳过镜像跨境传输、服务器本地增量构建成功,部署到 8004,健康检查 `ok`,六步流程闭环完成。

> 反臃肿:里程碑超过 15 条时,把更早内容合并成一行摘要,保持本文件可快速阅读。
