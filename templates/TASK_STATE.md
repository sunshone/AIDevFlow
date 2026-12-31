# TASK_STATE — <task-name>

> 唯一恢复锚点。每次阶段流转/门禁裁决后更新。

## 当前状态

| 项 | 内容 |
|---|---|
| 任务名 | <task-name> |
| 模式 | <feature-new / feature-modify> |
| change_kind | <— / review-response / behavior-change / feature-removal> |
| operator | <算子名或 —> |
| pr_state | <not_pushed / in_review / merged> |
| execution_rhythm | <auto_until_gates / confirm_each_stage> |
| 当前阶段 | <intake / spec / design / implement / verify / retro / closed> |
| 下一步动作 | <谁、做什么、读/写什么产物> |
| 阻塞项 | <无 / 描述 + 等待谁> |
| origin_task | <— / 原任务目录或 PR 编号> |

## 门禁记录

| 门禁 | 轮次 | 裁决 | 报告/证据 | 呈报形态 | 日期 |
|---|---|---|---|---|---|
| 用户门禁 0（Intake Selection Gate） | 1 | <已确认/未确认> | INTAKE_DECISIONS.md | 选择单（AI 默认 + 备选） | |
| 阶段评审（<stage>） | 1 | <pass/fail> | <路径> | <全文入口/清单> | |
| 用户门禁 1 | — | <已放行/未放行> | USER_GATES.md | | |
| 用户门禁 2 | — | <已放行/未放行/按模式免> | USER_GATES.md | | |
| 用户门禁 3 | — | <已放行/未放行> | USER_GATES.md | | |

## 产物索引

- `INTAKE_DECISIONS.md`、`INTAKE_DECISIONS.json`（用户门禁 0 已确认记录）
- `PROMPT.md`、`PLUGINS.md`、`plugins.lock.json`
- `architect/SPEC.md`、`architect/DESIGN.md`、`architect/SUMMARY.md`
- `developer/IMPLEMENTATION.md`、`developer/PR.md`
- `verifier/VERIFY.md`
- `reviewer/SPEC_REVIEW.md`、`DESIGN_REVIEW.md`、`CODE_REVIEW.md`、`RESULT_REVIEW.md`
- 模式附录：`BASELINE.md`、`IMPACT_ANALYSIS.md`、`REVIEW_TRIAGE.md`、`REMOVAL_CHECKLIST.md`
- `plugins/<id>/` 检查输出、`commits/`、`upstream/`

## 快照与裁决

- 产物返工原地刷新，不加版本号；轮次历史只在本文件门禁记录追加。
- 歧义裁决记录：`Ruling: <决定> — <理由> — <错误代价>`。
- 超过修复轮次上限、语义分歧未裁决、外部动作未确认时停止并上报。
