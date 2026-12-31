---
name: review-diff
description: 任一评审门禁使用：结构对照 + 插件检查聚合 + 内容评审，产出 pass/fail 二值裁决与归属意见
---

# 评审（review-diff）

## 步骤

1. 读当前阶段产物、模板、`PLUGINS.md` 与 `TASK_STATE.md`；确认评审范围与门禁类型。
2. 结构对照：运行 `python3 scripts/check.py artifacts --task <task> --stage <stage>` 校验必需产物与 H1/H2 标题集合，并人工复核编号风格；不符直接 `fail`（归属 docs）。
3. 跑/核对插件检查：`scripts/run-checks.sh --task <task> --stage <stage>` 的 script 结果与 checklist 清单；逐项确认 blocker；任一 blocker 失败即 `fail`。检查结果引用 `tasks/<task>/plugins/<id>/`。
4. 内容评审：
   - spec：范围单一、验收可验证、可行性有依据、无编造锚点；
   - design：不越 SPEC、契约对照完整、修改边界合规、测试/回归策略成立；
   - code：格式结论、范围合规、测试覆盖、文档同步、提交历史符合 `pr_state`、无未授权框架改动；
   - verify/result：对照验收标准逐条核对、证据当轮有效、失败未豁免。
5. 额外核对 active 插件声明（如 review-response 的回复覆盖、removal 的删除清单、behavior-change 的回归矩阵）。
6. 写 `reviewer/<阶段>_REVIEW.md`：结构对照、检查汇总、问题清单（按 severity 与归属）、裁决（仅 `pass`/`fail`）。复审先逐条核对上轮问题再全量重审。

## 禁止

- 只指问题不打补丁；无证据驳回；以环境/既有问题放行失败；口头放行。
