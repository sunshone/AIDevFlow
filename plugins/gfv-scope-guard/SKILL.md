---
name: gfv-scope-guard
description: GFV 算子开发的范围铁律：只改计划类与算子实现类、框架核心只读、一任务一变体、状态选型对齐 Flink 原生
---

# GFV 修改边界与任务粒度

领域规则（GFV 有状态算子开发）。

## 铁律

1. **修改边界**：只触碰执行计划类与算子实现——计划翻译（影子 ExecNode、`StatefulPlanner` 分派分支）、计划节点新增类与 serde 注册（`StatefulPlanNode.h` 只增不改既有节点类）、`velox/experimental/stateful/<目录>/<Operator>.h/.cpp` 与其单测、velox4j 镜像类、gluten 接线。
2. **框架核心只读**：算子基类、状态后端与句柄实现、RowContainer、serde 基础设施、通用工具、`experimental/stateful` 之外的 velox 原生代码——不新增 API、不改签名、不删除、不改行为。
3. **接口是合约**：认为既有接口不可用须写入待裁决项说明原因并经用户裁决；能力不够属 `feasible with upstream dependency`，经用户显式授权后单列验证边界，绝不静默扩展框架。
4. **一任务一变体**：同族多变体拆独立任务/PR；SPEC 将其余变体列范围外并标注后续任务。
5. **状态选型照 Flink 原生**：Flink 用 keyed state 的算子必须用 keyed state（`HeapKeyedStateBackend` typed API + 对应句柄）；偏离须给 Flink 源码依据并经用户门禁 1 裁决。

## 检查清单

见 `checklists/scope.md`；设计评审与代码评审都需逐项确认并在评审报告引用结论。
