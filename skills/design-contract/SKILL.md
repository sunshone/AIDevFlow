---
name: design-contract
description: design 阶段使用：按模板产出可执行设计（契约对照、受影响文件、状态/生命周期、测试策略、待裁决项），并准备用户门禁 1
---

# DESIGN 编写

## 输入

- 已通过的 `architect/SPEC.md`、`PLUGINS.md`、active 插件的 constraint/check 规则与 checklist；
- 算子卡、契约文档、本地源码（事实来源）。

## 步骤

1. 按 `templates/DESIGN.md` 逐节填写：方案与复用决策、契约对照、受影响文件、执行与数据流、checkpoint/状态语义（如适用）、测试策略、风险与待裁决项、回滚/回归（修改类）。
2. 每个方案选择给对比与依据；受影响文件只列插件允许的范围；框架核心不修改（若插件有此约束）。
3. `feature-modify`：从 `BASELINE.md`/`IMPACT_ANALYSIS.md` 出发说明新旧差异、回归矩阵与回滚策略；`review-response` 小改可按 `stage_policy: light` 精简但保留必填节。
4. 按 active 插件清单逐项自查，把结论/证据写入 DESIGN 或检查文件。
5. reviewer 评审通过后停在用户门禁 1：整理材料清单全文入口与决策点清单交 controller 呈报，答复落 `USER_GATES.md` 后才进入 implement。

## 输出

- `architect/DESIGN.md`、`reviewer/DESIGN_REVIEW.md`；必要的 `tasks/<task>/plugins/<id>/design-check.md`；用户门禁 1 记录。
