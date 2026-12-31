---
name: change-behavior-update
description: behavior-change 子模式：限定在既有实现上做行为/缺陷/选项修正，强制新旧行为对照与回归矩阵
---

# behavior-change（行为变更）

## 规则

- 从 `BASELINE.md` 出发写清“当前行为 → 目标行为”与不变项；范围外修改拒绝。
- spec/design 允许 `light`（精简），但必须包含：新旧差异、受影响接口/状态/测试/文档、回归矩阵、回滚方式。
- 实现：先写/更新测试证明新行为（改旧断言需在 IMPLEMENTATION 说明原因）；最小改动，不做顺手重构。
- 验证：新增行为证据 + 相关旧测试全程回归 + 文档/卡片同步；跨层/状态/语义改动升级为 `strict` 门禁。
- 卡片若语义变更则走 `update-knowledge-card` 更新并重标 verified_at。

## 检查清单

- [ ] 新旧行为对照与不变项明确（`checklists/behavior.md`）
- [ ] 新行为测试先失败后通过
- [ ] 回归矩阵覆盖受影响测试与端到端
- [ ] 文档与知识卡同步
