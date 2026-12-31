---
name: mode-feature-new
description: feature-new 模式规则：先确认算子卡已 verified，完整 SPEC/DESIGN，TDD 新功能，新增与回归验证
---

# feature-new（功能新实现）

## 规则

1. 算子卡门禁（blocker）：`operator` 指定的卡片必须存在且 `status: verified`；缺失/draft/stale 先执行 `research-operator-card`，不得带未核实语义进入 design。
2. SPEC 范围只收一个变体或明确目标；同族其他变体列范围外与后续任务。
3. DESIGN 按完整模板产出（契约、受影响文件、执行流、测试策略、风险/待裁决），所有断言有来源。
4. IMPLEMENT 按 TDD 先失败测试后最小实现；不改设计范围外文件；框架核心只读（由领域插件检查）。
5. VERIFY 必须包含新增行为的单测/端到端证据与既有回归；不得把编译成功当验证通过。
6. RETRO 更新算子卡（`update-knowledge-card`）并记录遗留问题。

## 检查清单

- [ ] 卡片 status=verified 且元数据完整（见 `checklists/card.md`）
- [ ] SPEC/DESIGN 标题结构对照模板
- [ ] 新增测试能在无实现时失败、实现后通过
- [ ] 验证证据为当轮命令输出
