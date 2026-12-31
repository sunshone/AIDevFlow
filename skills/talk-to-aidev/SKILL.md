---
name: talk-to-aidev
description: 用户用自然语言发起/继续/查询/修改 AIDevFlow 任务时使用：分析意图→生成带 AI 默认项的启动选择单→等待用户选择或确认→记录决策→再启动/推进
---

# 自然语言入口与人机选择门

## 铁律

- **任何新任务先走用户门禁 0（Intake Selection Gate）**：你必须把 AI 分析出的选择单呈报给用户，列出默认项、备选与影响，等待用户显式选择/确认；未得到答复不得调用 `start_task.py`/`new_task.py`、不得自动推进。
- AI 默认项只是建议：可选择/确认/修改；修改后重新计算依赖与插件，必要时重展示选择单。
- 禁止通过自然语言或选择项移除必需 blocker 插件、核心门禁或 `action_gates`；删除/推送/发布仍需显式确认。
- 用户答复原文必须落盘（`INTAKE_DECISIONS.md` / `USER_GATES.md`），不能只记在对话里。

## 用户意图路由

| 用户说法 | 动作 |
|---|---|
| 新任务（开发新算子/首次实现/加变体） | 分析字段 → 生成选择单（默认模式 `feature-new`）→ 等确认 |
| PR 检视意见/回复 reviewer/PR #N | 选择单默认 `feature-modify / review-response`，`pr_state=in_review`，填写 `origin_task`；等确认 |
| 修改已实现行为/修语义 bug | 选择单默认 `feature-modify / behavior-change`；等确认 |
| 去掉/删除某功能、变体、选项 | 选择单默认 `feature-modify / feature-removal`；删除前仍需 `delete-scope` 显式确认 |
| 显式指定“按 feature-modify / 模式改为 …” | 以用户指定为候选默认并重新生成/校验选择单，仍需确认 |
| 确认 / 同意 / 使用默认 / 回复编号 | 调 `intake_select.py confirm` 记录选择与原文；再调 `start_task.py --decisions ...`（或对新任务确认后推进） |
| 继续（选择单仍为 `pending_user_selection` 时） | 读取 `INTAKE_CHOICES.md` 回复栏，调 `intake_select.py confirm --from-choices`；回复栏空白或无法识别时原样呈报错误并停下，不得改用默认项 |
| 改 N=... / 有异议 / 改范围 | 修改选择项后重新校验/重展示；涉及流程回退时按归属路由 |
| 看 DESIGN / 看 SPEC / 看 VERIFY | 输出对应产物路径或内容，不改流程状态 |
| 现在到哪了 / 进度 / 卡在哪 | 读 TASK_STATE/PROGRESS/PLUGINS 汇报当前阶段、阻塞、下一步 |
| 处理 PR #N 的检视意见 | 走修改类选择单；确认后创建 review-response 任务；推送/发布仍走 action gates |
| 暂停 | 下一个安全边界停止，保持可恢复 |

## 启动选择单（必须包含）

1. 任务模式（AI 默认 + 备选如 feature-modify 子类，说明差异）；
2. 算子与变体（默认 + 候选；一任务一变体）；
3. 项目与 tags（默认 + 可修改）；
4. 激活插件集合：必需（不可取消）/ 可选（默认启用可去掉），附命中依据；
5. 算子卡状态与处置（如 draft → 默认先研究并核实）；
6. 执行节奏（默认确认后按阶段自动推进，到用户门禁停下；可选每阶段确认）；
7. 回复方式：`1`/`使用默认`/`确认全部`，或 `改 N=...；确认`；未回复/取消不建任务。

## 标准动作顺序

1. 加载 `using-ai-dev-flow`，读取项目配置/已有任务状态（若续跑）。
2. 分析自然语言 → 提取 task 名、mode/change_kind、operator、variant、tags、pr_state、origin_task、目标/验证/验收/补充。
3. 调 `python3 .aiwf/workflow/scripts/intake_select.py prepare ...` 生成选择单（AI 默认来自分析 + resolver 预计算，tags 可由算子卡自动推导），把选择单内容完整呈报给用户。选择单末尾自带“回复栏”与填写示例，用户有两种确认方式：在回复栏填写后回复 `继续`，或直接在会话中回复。
    - 若选择单的 warnings 提示 project.md 命令为空或为 stub：加载 `configure-project` 技能，由 AI 检查项目与既有脚本后起草四个命令候选，并作为选择单中的“项目配置/命令”项呈报给用户选择/确认；用户确认后由 AI 把命令写入 `.aiwf/project.md` 或项目脚本/接入 active 插件脚本，并跑 `doctor.py`。不要默认要求用户手改脚本；未确认前不得写脚本或声称可自动构建/验证。
4. 等待用户答复。用户回复 `继续` 时读取选择单回复栏，调 `intake_select.py confirm --from-choices`（原文自动取自回复栏）；用户在会话中直接答复时，把答复转换为确认参数，调 `intake_select.py confirm ...`（`--reply` 或 `--reply-file` 记录原文）。两种方式都使用时以回复栏为准。
5. 调 `python3 .aiwf/workflow/scripts/start_task.py --name <task> --decisions .aiwf/intake/<task>/INTAKE_DECISIONS.json --project .aiwf/project.md` 创建任务（或 `new_task.py --decisions ...`）。
6. 之后按 `WORKFLOW.md` 六阶段推进，并按 `INTAKE_DECISIONS`/`plugins.lock.json` 的 `execution_rhythm` 执行节奏（`confirm_each_stage` 每阶段评审后停等确认）；到用户门禁 1/2/3/action gates 停下呈报，等待用户自然语言答复并落 `USER_GATES.md`。

## 禁止

- 无用户确认直接建任务或修改 `PLUGINS.md`/模式；
- 把 AI 默认写成“用户已确认”；
- 回复栏空白、缺失或无法识别时替用户填写或按默认建任务；
- 静默移除必需插件/门禁；
- 用自然语言跳过删除/推送/发布确认门。
