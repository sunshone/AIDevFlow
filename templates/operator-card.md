---
id: <operator-id>
family: <family>
variants: [<variant>]
operator_kind: <stateful / expression / aggregate / other>
status: draft              # draft | verified | stale
verified_at: ""            # 验证日期 YYYY-MM-DD
source_flink_version: ""
source_commit: ""
reviewed_by: ""
---

# 算子知识卡 — <算子名>

## 身份与范围

- 身份：
- 变体列表：
- 范围内：
- 范围外（后续任务）：
- 一任务一变体说明：

## 来源锚点

- Flink/平台源码：<文件路径 + 类/函数 + 版本/commit>
- 框架/实现契约：<路径 + 版本>
- 验证来源：

## 语义与 changelog

- 触发与节奏：
- 输出与更新/撤回规则：
- 边界行为：

## 参数

| 字段/配置 | 含义 | 默认/约束 | 来源 |
|---|---|---|---|
| | | | |

## 状态模型

- keyed/operator 属性与依据：
- 句柄/状态形态：
- TTL/timer/watermark：

## 平台映射与契约

- 计划改写点：
- 执行/算子映射：
- 已知实现边界：

## 验证矩阵

| 用例/SQL | 输入 | 期望/对比基线 | 验证级别 |
|---|---|---|---|
| | | | |

## 陷阱与范围外

- 易混淆点：
- 已知陷阱：

## 开放问题

- <未核实项；必须显式列出>
