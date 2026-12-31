---
task: rank-<variant>
mode: feature-new
change_kind:
operator: rank
tags: [operator-development, stateful]
pr_state: not_pushed
origin_task:
---

# Rank 任务 prompt 模板

- 算子：Rank（变体：<ROW_NUMBER | RANK | DENSE_RANK，仅做一个>）
- 目标：<按指定分区键与排序键完成该变体的 rank 计算与输出；明确 Top-1/Top-N、是否输出 rank 列>
- 验证：<指定 SQL/nexmark 或自构有界输入，与原生 Flink 对比 changelog 输出>
- 验收：<changelog 与更新/撤回语义正确；既有查询不回归；状态/性能约束>
- 补充：先读 `knowledge/operators/rank/card.md` 并核实为 verified；框架核心文件不改；一任务一变体；范围外变体列后续任务
