---
name: research-operator-card
description: 当算子知识卡缺失、draft 或 stale 时使用：调研本地源码与契约，产出带锚点的算子卡并暴露开放问题
---

# 算子知识卡研究

## 何时使用

- `operator` 已指定但 `knowledge/operators/<op>/card.md` 缺失；
- 卡片 `status: draft` 或 `stale`；
- SPEC 阶段发现卡片锚点与本地源码不一致。

## 步骤

1. 读 `templates/operator-card.md` 与现有卡片（若有），列出已知与待核实项。
2. 在本地源码/文档中核实并记录锚点（文件路径 + 类/函数名 + 版本或 commit）：
   - 算子语义、变体、参数、触发节奏与输出 changelog；
   - 状态模型（keyed/operator、句柄、TTL/timer/watermark）；
   - 计划改写/执行映射与实现契约版本；
   - 单测维度、端到端用例与对比基线；
   - 已知陷阱、易混淆点、范围外变体。
3. 写入卡片：每条结论带锚点；未核实项写进“开放问题”，禁止编造。
4. 评审后把 `status` 改为 `verified` 并填 `verified_at`、`source_commit`、`reviewed_by`；未核实完保持 `draft`。
5. 若源码不可得，停在开放问题并上报，不得带猜测进入 design。

## 输出

- 更新后的 `knowledge/operators/<op>/card.md`（项目 overlay 优先）。
- 必要的 `prompt.md` / 验证用例引用更新说明。
