---
name: update-knowledge-card
description: 任务 retro 或发现新语义/陷阱/验证用例时使用：回写算子知识卡、契约与插件经验并更新验证元数据
---

# 更新知识资产

## 触发

- 验收通过后的 retro；
- 实现/验证中发现卡片缺失、过时或错误；
- review-response 暴露新的语义边界或测试用例。

## 步骤

1. 定位对应 `knowledge/operators/<op>/card.md`（overlay 优先）或契约/插件文档。
2. 仅更新有来源锚点的内容：语义、状态、映射、验证用例、陷阱；写清来源路径/版本与日期。
3. 未核实内容放开放问题；不要把实现细节写成平台语义。
4. 更新元数据：`verified_at`、`source_commit`、`reviewed_by`；已失效应标 `stale` 或 `draft`。
5. 流程改进建议写到 `plugins/` 提案或 RETROSPECTIVE，不直接改内核；核心/插件变更需另行评审与版本升级。
