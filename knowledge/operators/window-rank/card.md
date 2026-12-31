---
id: window-rank
family: window-rank
variants: [WINDOW_ROW_NUMBER, WINDOW_RANK, WINDOW_DENSE_RANK]
operator_kind: stateful
status: draft
verified_at: ""
source_flink_version: release-1.19
source_commit: ""
reviewed_by: ""
---

# 算子知识卡 — window-rank（种子/待调研）

> 种子卡片：尚未按 Flink/GFV 源码核实。进入 design 前必须走 `research-operator-card`，把开放问题逐项补齐并标 `verified`。

## 身份与范围

- 身份：窗口内 Rank 算子（与流式 `stream-exec-rank` 不同；具体 Flink ExecNode/类名待核实，候选为 `StreamExecWindowRank`）。
- 变体列表：待核实（按窗口类型、rank 函数、rank range、outputRankNumber 拆分；一任务只做一个变体）。
- 范围内：待 SPEC 明确一个窗口类型 + 一个 rank 变体。
- 范围外（后续任务）：其他窗口类型与 rank 变体；非窗口 Rank 归 `rank` 卡。
- 一任务一变体说明：窗口类型、rank 函数、是否输出 rank 列等组合在 SPEC 中固定。

## 来源锚点

- Flink planner/ExecNode/Runtime：待核实（检索 `StreamExecWindowRank`、窗口 rank 规则与运行时类、窗口聚合/排序相关实现）。
- GFV 映射与契约：待核实（planner shadow 节点、StatefulPlanner 分派、velox4j 镜像、velox 算子类）。
- 验证来源：待核实（nexmark 或自构窗口 SQL）。

## 语义与 changelog

- 触发与节奏：待核实（窗口触发/清理、迟到数据与 watermark 语义）。
- 输出与更新/撤回规则：待核实（窗口 rank 输出的 changelog 类型与 update 语义）。
- 边界行为：空窗口、迟到数据、并列排序、窗口结束清理。

## 参数

| 字段/配置 | 含义 | 默认/约束 | 来源 |
|---|---|---|---|
| 待核实 | 窗口定义/时间属性 | | |
| rankType / rankRange / sortSpec / outputRankNumber | 待核实 | | |

## 状态模型

- keyed/operator 属性与依据：待核实（keyed state vs 窗口命名空间）。
- 句柄/状态形态：待核实。
- TTL/timer/watermark：待核实（窗口清理与 timer 语义）。

## 平台映射与契约

- 计划改写点：待核实。
- 执行/算子映射：待核实。
- 已知实现边界：待核实（对照实现契约版本与本地源码）。

## 验证矩阵

| 用例/SQL | 输入 | 期望/对比基线 | 验证级别 |
|---|---|---|---|
| 基础窗口 rank（待补 SQL） | 固定输入 | 原生 Flink vs GFV changelog 折叠精确一致 | L2+L3 |
| 并列排序 + 无 tie-breaker | 自构输入 | 核实行为并记录限制 | L2 |
| 迟到数据/窗口清理 | 自构输入 | 核实与 Flink 一致或记录差异 | L2+L3 |
| 窗口边界与空输入 | 自构输入 | 与 Flink 一致 | L2 |

## 陷阱与范围外

- 易混淆点：窗口 rank 与流式 rank 的语义、状态、清理与输出时机不同，不可复用同一 design 假设。
- 已知陷阱：待调研后补充（窗口清理时机、迟到数据、watermark、状态 TTL 与窗口 TTL 区别）。

## 开放问题

- Flink release-1.19 中 window rank 的准确 ExecNode、逻辑规则、runtime 类与参数（逐条查源码）。
- GFV 当前是否已有 window rank 映射；缺失时 SPEC 可行性结论与补偿方案。
- 窗口状态模型与实现契约的对应关系、checkpoint/restore 语义。
- 适用验证 SQL/nexmark query 与固定输入构造。
