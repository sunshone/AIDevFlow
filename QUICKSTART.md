# AIDevFlow 快速上手

> AIDevFlow 面向自然语言使用：在 opencode/claude 会话直接描述任务，AI 负责分析、生成带默认项的选择单、并在你确认后自动调用工作流脚本完成建任务与阶段推进。

## 安装

```bash
# 在 AIDevFlow 工程目录执行
bash scripts/install.sh --target /path/to/project --harness opencode
# harness 可选：opencode | claude | codex | generic

cd /path/to/project
python3 .aiwf/workflow/scripts/doctor.py --target .
# GFV 项目结构/命令接入应通过；缺 repos/ 会出现运行前置 WARN；e2e 用例/执行器在 verify 前由 e2e 脚本与 checklist 检查；非 GFV 未配置命令时按提示补全

# 新开 opencode 会话（随后用自然语言发起任务；Claude Code 则执行 claude）
opencode
```

卸载（任选，默认删除 `.aiwf` 与安装内容，保留 tasks/tmp/e2e；`--keep-data` 保留配置/知识/选择记录）：

```bash
bash scripts/uninstall.sh --target /path/to/project --harness opencode
```

## 自然语言使用示例（推荐新用户）

完成安装、`doctor.py` 无缺项并**新开 opencode 会话**后，直接输入：

```text
帮我用 AIDevFlow 为 GFV 开发 windowRank 算子（只做 ROW_NUMBER 变体），按 Flink 1.19 语义，完成后与原生 Flink 对比验证。
```

| 步骤 | 你会看到/需要做 |
|---|---|
| 1 | AI 分析并输出**启动选择单**：模式 feature-new、算子 window-rank、变体、tags、激活插件（必需/可选）、卡片处置（draft→先 research）、执行节奏；若缺命令，AI 先用 `configure-project` 检查项目起草命令候选并作为选择项交你确认 |
| 2 | 你确认选择单，二选一：在 `INTAKE_CHOICES.md` 末尾的**回复栏**填写后回复 `继续`；或直接回复 `1` / `使用默认` / `确认全部`，或 `改 2=...；改 4=去掉 personal-style；确认`。回复栏空白或无法识别时不建任务 |
| 3 | AI 记录 `INTAKE_DECISIONS.md/json`，调用 `start_task.py --decisions ...` 建任务，随后自动进入卡片研究/spec/design… |
| 4 | 到用户门禁 1/2/3 或 action gate 时停下呈报；你回复 `确认` / `看 DESIGN` / `改 X` / `继续` / `现在到哪了` / `暂停` 等 |
| 5 | 全程只需在门禁与关键歧义处参与；agent 自动执行脚本命令与阶段流转 |

## 用户门禁

| 门禁 | 时机 | 交互 |
|---|---|---|
| 用户门禁 0（选择门） | 建任务前 | 选择单：AI 默认项 + 备选 + 回复栏（附示例）；必需插件不可取消，可选插件可取消；填写回复栏后回复 `继续`，或直接在会话回复；未确认不建任务 |
| 用户门禁 1 | design 评审通过后 | 呈报 DESIGN 与决策点，逐条确认 |
| 用户门禁 2 | code 评审后 | 按门禁模式确认/报告 |
| 用户门禁 3 | verify 评审通过后 | 确认放行 retro |
| action gates | 推送/发布/删除等外部动作前 | 显式确认，原文落 `USER_GATES.md` |

## 模式与记录

- `feature-new`：新算子/新变体首次实现；需算子卡 verified（draft 先 `research-operator-card`）。
- `feature-modify`：`review-response`（PR 检视）、`behavior-change`（改行为/修 bug）、`feature-removal`（去除功能，删除前必须显式确认）。
- 记录文件：`tasks/<task>/INTAKE_DECISIONS.md/json`、`TASK_STATE.md`、`PLUGINS.md`、`USER_GATES.md`、`PROGRESS.md`。
