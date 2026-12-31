---
language: zh
output_style: conclusion-first-evidence-tables
interaction_mode: selection-gate-required   # 入口必须人机选择确认（AI 默认 + 备选）
gate_mode: standard
max_fix_rounds: 3
autonomy: continuous-until-stop
commit_style: conventional-commits
branch_prefix: feat/
artifact_roots:
  tasks: tasks
  tmp: tmp
  e2e: e2e
---

# 个人偏好（profile）

> 该文件是个人风格与默认值的唯一来源；目标项目可在 `.aiwf/preferences.md` 覆盖。首次使用后按体感调整。

| 配置项 | 默认 | 说明 |
|---|---|---|
| `language` | 中文 | 产物与汇报语言 |
| `interaction_mode` | `selection-gate-required` | 入口必须经用户门禁 0（AI 默认选项 + 人工选择/确认）才建任务；不可无确认自动推进 |
| `output_style` | 结论优先 + 依据/对照/边界 + 表格 + 文件路径锚点 | 汇报格式 |
| `gate_mode` | `standard` | `strict`（用户门禁 1+2+3）/ `standard`（1+3，2 仅报告）/ `fast`（仅 1） |
| `max_fix_rounds` | 3 | 修复循环轮次上限，超限升级人工裁决 |
| `autonomy` | 阶段内连续执行，只在停止条件暂停 | 停止条件见 `WORKFLOW.md` 第 8 节 |
| `commit_style` | Conventional Commits | 提交信息风格 |
| `branch_prefix` | `feat/` | 任务分支前缀；修改类可按需设 `fix/` |
| `artifact_roots` | `tasks/`、`tmp/`、`e2e/` | 可由项目配置覆盖 |
| 需求模糊处理 | 缺失且影响设计时问 1 个关键问题，其余按默认并标“假设” | 提问策略 |
| 评审严苛度 | HIGH/必改拦门，MED/LOW 建议 | 评审口径 |
| 风险偏好 | 高风险（状态/跨层/删除）自动升级 `strict` | 门禁策略 |
