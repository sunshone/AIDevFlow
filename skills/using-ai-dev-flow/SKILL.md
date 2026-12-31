---
name: using-ai-dev-flow
description: 每次进入 AIDevFlow 会话/任务时首先加载：先完成人机启动选择门，再确定当前阶段、读 PLUGINS 与 TASK_STATE、按 active 插件加载阶段技能与检查
---

# 使用 AIDevFlow

## 铁律

1. **先过用户门禁 0（Intake Selection Gate）**：任何新任务都必须先用 `talk-to-aidev` 分析并呈报选择单（AI 默认项 + 备选/影响），等待用户显式选择或确认默认，再由 `intake_select.py confirm` 生成 `INTAKE_DECISIONS.md/json`；没有已确认的 decisions 文件不得创建任务或推进阶段。
2. 回应或动手前先读 `tasks/<task>/TASK_STATE.md`、`PLUGINS.md`、`INTAKE_DECISIONS.md`、`PROMPT.md`；恢复断点以这些文件为准，不以聊天记忆为准。
3. 阶段顺序固定：`intake → spec → design → implement → verify → retro`；未过门禁不得进入下一阶段，不得跳过用户门禁或插件 `action_gates`。
4. 只加载当前阶段的 core 技能与 `PLUGINS.md` 中该阶段 active 插件的 SKILL/checklists/references/scripts 引用；未激活插件不进入工作上下文。
5. 核心评审只有 `pass` / `fail`；任何插件 `blocker` 检查失败即门禁 `fail`。
6. 产物落 `tasks/<task>/`，模板标题集合不可改；插件检查结果落 `tasks/<task>/plugins/<id>/`。
7. 派发子代理只传 brief、产物路径、约束与检查清单；不粘贴会话历史；不支持子代理时内联执行但保持同样产物与检查。
8. 用户交互集中在当前主会话；用户答复原文追加到 `USER_GATES.md`；推送、发布、删除等外部动作必须先过对应确认门。

## 自然语言入口

- 用户可以直接用自然语言描述任务，不需要手写 prompt frontmatter；先加载 `talk-to-aidev`，由它分析意图并生成选择单。
- 选择单必须由用户确认/修改后才调用 `start_task.py`（或 `new_task.py --decisions <已确认 decisions>`）；禁止无确认自动建任务、改模式或改插件集合。用户可在选择单回复栏填写后回复 `继续`（读取回复栏并 `confirm --from-choices`），也可直接在会话中回复；回复栏空白时必须停下呈报，不得按默认建任务。
- 自然语言中的“继续/确认/看某产物/改范围/处理 PR 意见/去掉某功能/状态”等指令按 `talk-to-aidev` 的意图表处理；改动模式/范围/插件时重新打开用户门禁 0 并记录。
- 执行节奏以 `INTAKE_DECISIONS`/`plugins.lock.json` 的 `execution_rhythm` 为准：`confirm_each_stage` 时每个阶段评审通过后停等用户确认；`auto_until_gates` 时阶段内连续执行。
- 若项目配置未就绪（项目/ harness 为默认值，或 build/format/test/e2e 命令为空/为 stub）：先运行 `scripts/doctor.py --target .` 查看缺项；用 `scripts/init_project.py --target . --write` 更新可探测项；命令缺失/为 stub 时加载 `configure-project` 技能，由 AI 检查项目起草候选并经用户在启动选择单确认后写入 `.aiwf/project.md`/项目脚本（或接入 active 插件脚本）。不要要求用户手改脚本，也不要假设未配置的命令可用。

## 每阶段开始

1. 读 `TASK_STATE.md` 确认阶段与下一步。
2. 读 `PLUGINS.md` 确认本阶段 active 插件与检查。
3. 执行 `scripts/task-brief.sh <task> <stage>` 生成/查看阶段 brief（若脚本可用）；阶段评审前运行 `python3 scripts/check.py artifacts --task <task> --stage <stage>` 校验产物存在性与标题结构。
4. 加载 core 阶段技能 → 按 brief 读插件文件 → 执行阶段任务 → 跑 `scripts/run-checks.sh --task <task> --stage <stage>` → 交 reviewer。

## 模式提示

- `feature-new`：先确认算子知识卡存在且 `verified`；没有则先走 `research-operator-card`。
- `feature-modify`：先锁定 `BASELINE.md` 与 `IMPACT_ANALYSIS.md`；`review-response` 只追加已评审 commit 历史；`feature-removal` 删除前必须获得用户确认。

## 停止条件

不可逆/破坏性操作；安全敏感动作；工作区外副作用（合并、推送、发布、删除）；计划不可行或每步只能靠猜；语义分歧未裁决；插件 blocker 无法解决；修复轮次超上限。其余连续执行。
