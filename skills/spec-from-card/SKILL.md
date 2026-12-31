---
name: spec-from-card
description: spec 阶段使用：依据算子知识卡、active 插件规则与源码事实产出 SPEC，并交 reviewer 二值评审
---

# SPEC 编写

## 输入

- `tasks/<task>/PROMPT.md`、`PLUGINS.md`、`TASK_STATE.md`；
- 算子卡（`feature-new` 必须 `verified`；`feature-modify` 读基线与本任务范围）；
- active 插件在 spec 阶段的规则与知识引用。

## 步骤

1. 读取模板 `templates/SPEC.md`，保持标题结构逐字一致。
2. 填任务信息、可行性评估（四选一结论：feasible / feasible with constraints / feasible with upstream dependency / not feasible）、目标与范围、接口规格、行为规格、验收标准、验证计划。
3. `feature-new`：范围只收一个变体或一个明确目标；同族其他变体列范围外与后续任务。
4. `feature-modify`：同时产出/更新 `BASELINE.md` 与 `IMPACT_ANALYSIS.md`；`review-response` 产出 `REVIEW_TRIAGE.md`；`feature-removal` 产出 `REMOVAL_CHECKLIST.md`。
5. 每条结论带来源锚点或插件规则 id；未知项写开放问题与假设。
6. 落盘前结构自检；交 reviewer 评审；`fail` 时原地刷新并重审。

## 输出

- `architect/SPEC.md`、`reviewer/SPEC_REVIEW.md`；模式附录按 active 插件必填。
