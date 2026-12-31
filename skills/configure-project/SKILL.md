---
name: configure-project
description: 当 .aiwf/project.md 的命令为空或为 stub 时使用：AI 检查项目仓库、既有脚本与 active 插件脚本，起草 build/format/test/e2e 命令候选，经人机选择确认后由 AI 写入 .aiwf/project.md 或项目脚本并复检，无需用户手改
---

# 项目命令配置（AI 自动探测 + 人工确认）

## 何时使用

- `doctor.py` 或 `intake_select.py prepare` 的 warnings 提示 `build_cmd/format_cmd/test_cmd/e2e_cmd` 为空或仍为 stub；
- 用户要求“帮我检查并配置项目构建/测试命令”。

## 铁律

- **不要让用户手改 `project.md`、项目脚本或 `.aiwf/scripts` 作为默认路径**：由你检查项目并起草候选，用户只在选择单/选择门确认或选择候选。
- **未经用户确认不写入脚本、不执行长构建/集群命令**；命令候选必须附证据路径（仓库构建文件、既有脚本、文档）与影响（耗时/是否启动集群）。
- 无法可靠推导的命令不得编造：给出选项（复用已有脚本 / 暂留 stub 并记录阻塞 / 请用户提供），并说明风险。
- 写入的命令必须非交互、退出码真实（成功 0 失败非 0），日志由你在执行阶段重定向到 `tmp/<task>/logs/cmd-outputs/`。

## 步骤

1. 读 `.aiwf/project.md` 与 `doctor.py` 输出，确认哪些命令缺失。
2. 检查项目（只读）：仓库目录结构、构建/测试清单（如构建配置、包管理文件、已有脚本目录、README/文档）、已有可复用脚本；同时查阅 `PLUGINS.md` 中 active 插件的 `references/` 与 `scripts/`（能力插件可能提供候选命令知识与模板）；不要凭印象猜命令。
3. 起草四个候选命令及包装脚本内容：
   - `build`：编译/构建产物需要执行的命令或既有脚本；
   - `format`：格式检查或修复命令；
   - `test`：相关单元测试命令；
   - `e2e`：端到端/双跑验证命令（如项目有）。
   每项标注：命令、依据（文件路径/已有脚本）、预计耗时、是否依赖外部环境（集群/网络）、失败时的处理。
4. 把候选作为**启动选择单中的“项目配置/命令”项**呈报用户：默认采用 AI 候选（或复用已有脚本），备选为分项修改/暂不配置；等待用户显式选择/确认。
5. 用户确认后由你写入：
   - 若 active 插件已提供现成能力脚本（见 `PLUGINS.md`/插件 `scripts/`），直接把 `.aiwf/project.md` 的四个字段指向对应插件脚本（或 `init_project.py --write` 自动接入）；
   - 否则把候选命令直接写入 `.aiwf/project.md` 的四个字段，或写项目 `scripts/` 下的包装脚本并在 project.md 指向它；
   - 不再创建 `.aiwf/scripts/` 目录；随后运行 `python3 .aiwf/workflow/scripts/doctor.py --target .`（确认命令不再是 stub/空），必要时重跑 `init_project.py --target . --write`。
   - 不再默认让用户手改脚本。
6. 把用户选择与依据写入 `INTAKE_DECISIONS.md` / `USER_GATES.md`；随后按 `talk-to-aidev` 流程继续确认启动选择单。

## 输出

- 更新后的 `.aiwf/project.md`（四个命令指向真实命令、项目脚本或插件脚本）；
- doctor 无“命令未配置”告警；
- 选择记录（用户原文 + 依据）。
