---
task: window-rank-<variant>
mode: feature-new
change_kind:
operator: window-rank
tags: [operator-development, stateful]
pr_state: not_pushed
origin_task:
---

# WindowRank 任务 prompt 模板

> 使用前先跑 `research-operator-card` 把 `knowledge/operators/window-rank/card.md` 从 draft 核实为 verified。

- 算子：WindowRank（变体：<窗口类型 + rank 函数/范围，仅做一个>）
- 目标：<在指定窗口语义内完成 rank 计算与输出；明确窗口边界/清理/迟到数据处理>
- 验证：<指定窗口 SQL/nexmark 或自构有界输入，与原生 Flink 对比 changelog 输出>
- 验收：<窗口 rank 输出 changelog 正确；窗口清理/水位线行为一致；既有查询不回归>
- 补充：先读 `knowledge/operators/window-rank/card.md` 并核实为 verified；框架核心文件不改；一任务一变体
