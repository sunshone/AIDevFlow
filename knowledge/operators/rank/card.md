---
id: rank
family: rank
variants: [ROW_NUMBER, RANK, DENSE_RANK]
operator_kind: stateful
status: draft
verified_at: ""
source_flink_version: release-1.19
source_commit: ""
reviewed_by: ""
---

# 算子知识卡 — stream-exec-rank

> 种子卡片：内容来自既有内部参考笔记（范围 Flink release-1.19.3），**尚未按本地 Flink/GFV 源码逐条核实**；进入 design 前必须走 `research-operator-card` 复核并标 `verified`。

## 身份与范围

- 身份：流式 Rank 算子（Top-N），执行节点 `stream-exec-rank`。
- 变体列表：planner 可携带 `ROW_NUMBER`、`RANK`、`DENSE_RANK`；流式 `StreamExecRank#translateToPlanInternal` 只接受流式 `ROW_NUMBER`。
- 范围内：一次任务只实现一个变体；若做 RANK/DENSE_RANK 或任意 N 支持，先核实与现有实现差异并单列任务。
- 范围外（后续任务）：window 专用 Rank 算子（`StreamExecWindowRank`）不在本卡范围，另建 `window-rank` 卡。
- 一任务一变体说明：Top-1、Top-N、offset/range、outputRankNumber 等组合按任务声明边界。

## 来源锚点

- Flink planner：`flink-table/flink-table-planner/src/main/scala/org/apache/flink/table/planner/plan/rules/logical/FlinkLogicalRankRule.scala`；`.../physical/stream/StreamPhysicalRankRule.scala`；`.../StreamPhysicalRank.scala`；`.../plan/utils/RankProcessStrategy.java`。
- Flink 执行节点：`flink-table/flink-table-planner/src/main/java/org/apache/flink/table/planner/plan/nodes/exec/stream/StreamExecRank.java`。
- Flink runtime：`AbstractTopNFunction`、`AppendOnlyFirstNFunction`、`FastTop1Function`、`AppendOnlyTopNFunction`、`UpdatableTopNFunction`、`RetractableTopNFunction`。
- GFV（待核实）：`repos/gluten/.../StreamExecRank.java`、`StatefulPlanner.cpp`、`AppendOnlyTopNRanker.cpp`、`StreamRankNode.java`、`StreamTopNNode.java`。

## 语义与 changelog

- 触发与节奏：持续维护每个分区内满足条件的行；新有竞争力行挤走旧行，retract 可能提升其他行；不是一次性批结果。
- 输出与更新/撤回规则：append-only 发 INSERT；离开 TopN 时按算法发 DELETE/update；输出 rank 或 offset 时按需发 `UPDATE_BEFORE`/`UPDATE_AFTER` 对（或省略 before image）。
- 边界行为：流式 RANK()/DENSE_RANK() 明确失败；Top-1 fast 路径相等 sort key 不隐含唯一性规则；非全序 ORDER BY 并列无确定性胜者，除非有 tie-breaker。
- 重要区分：`rownum <= 1` 不一定能转 Deduplicate，必须检查 sort、rank 输出与优化后计划；用 EXPLAIN 区分 `StreamExecRank`、`StreamExecDeduplicate`、window 专用算子。

## 参数

| 字段/配置 | 含义 | 默认/约束 | 来源 |
|---|---|---|---|
| rankType | ROW_NUMBER/RANK/DENSE_RANK | 流式 ExecNode 只接受 ROW_NUMBER | StreamExecRank#translateToPlanInternal |
| partitionSpec | 分区字段索引，同时为 keyed-state selector | — | 同上 |
| sortSpec | 有序字段索引、升降序、NULL 顺序 | translate 生成 comparator | 同上 |
| rankRange | 含两端 `[rankStart, rankEnd]` | 拒绝 `ConstantRankRangeWithoutEnd` | AbstractTopNFunction |
| outputRankNumber | 是否追加当前 rank 为最后输出字段 | 仅 rank 字段保留在 projection 时为 true | 同上 |
| rankStrategy | append-only/单调 upsert/完整 retract | 由 changelog/upsert key/单调性推导 | RankProcessStrategy |
| generateUpdateBefore | 是否发 UPDATE_BEFORE | 由 ChangelogPlanUtils 推导 | 同上 |
| table.exec.rank.topn-cache-size | TopN cache 预算，不是 N/正确性边界 | — | 同上 |
| State TTL | 状态保留时间 | 清理策略，不是 rank window | StateTtlConfig |

## 状态模型

- keyed/operator 属性与依据：待核实；卡片记录 Flink 侧按分区字段设置 keyed-state metadata 与 partition-key state 元数据。
- 句柄/状态形态：Top-1 使用 `ValueState<RowData>` + LRU cache；其他 append-only 使用 `MapState<sortKey, List<RowData>>` + TopNBuffer；retract 使用 `MapState` + 受管 sorted map + equaliser（待核实具体版本）。
- TTL/timer/watermark：这些 TopN function 不注册 event-time rank timer；配置后 state descriptor 启用 TTL；rowtime sort key 不清理状态；过早 TTL 会使 retract 失去正确性。

## 平台映射与契约

- 计划改写点：待核实（既有笔记记录 shadow `StreamExecRank#translateToPlanInternal` 保留 ROW_NUMBER 检查，硬编码 `limit = 1`；输出 rank 时构造 `TopNRowNumberNode`，否则 `TopNNode`，再包 `StreamTopNNode`/`StreamRankNode`/`StatefulPlanNode`/`GlutenOneInputOperator`）。
- 执行/算子映射：待核实（文档记录 `StatefulPlanner#transformStreamRankOperator` 创建 `StreamKeyedOperator`；`#transformOperator` 映射 `StreamTopNNode` 为 `AppendOnlyTopNRanker`）。
- 已知实现边界：既有笔记指出 shadow 未按 rankRange/rankStrategy 推导 limit 与 runtime 变体，Flink Top-10 语义未完整实现；`AppendOnlyTopNRanker` 为 append-only 批输出且 TTL TODO；Velox row-number 行为可能与 Flink 不同。均需本地源码复核。

## 验证矩阵

| 用例/SQL | 输入 | 期望/对比基线 | 验证级别 |
|---|---|---|---|
| Top-1 Rank（参考 nexmark q9：按 A.id 分区，按 B.price DESC, B.dateTime ASC 排序，范围 [1,1]，隐藏 rownum） | 固定输入 | 与原生 Flink 输出及 changelog 精确一致；确认非 Deduplicate | L2+L3 |
| Top-10 输出 rank（参考 nexmark q19：按 auction 分区，price DESC，范围 [1,10]，保留 rank_number） | 固定输入 | 与原生 Flink 对比；验证 outputRankNumber 与 retract/update | L2+L3 |
| 并列 sort key / 无 tie-breaker | 自构输入 | 核实确定性行为与 Flink 差异，记录限制 | L2 |
| 边界：空输入、单行、range 边界 | 自构输入 | 与 Flink 一致或显式记录差异 | L2 |
| 状态/TTL/恢复 | 自构输入 + snapshot | 待核实，按实现契约补充 | L2 |

## 陷阱与范围外

- 易混淆点：TopN cache size、rank end、state TTL 是三个独立控制项；隐藏 rank 列会改变 outputRankNumber 但不改变排名规则；offset/可变上界/retract 不能因节点同名推定等价。
- 已知陷阱：非全序 ORDER BY 并列无唯一胜者；TTL 过早清理破坏 retract 正确性；单凭 rownum<=1 误判为 Deduplicate。

## 开放问题

- 本地 Flink release-1.19 与 velox/gluten 实际实现是否与上述文档一致（需逐条核对源码与提交）。
- `StreamExecRank` 支持变体与 rankRange/rankStrategy 在本地 GFV 映射中哪些已实现、哪些缺失。
- 状态句柄与生命周期在本地实现契约中的准确落位（需对照 `stateful-operator-implementation.md` 与代码）。
