# 算子知识包（knowledge）

## 目录

```text
knowledge/
  operators/_template/card.md       # 模板
  operators/<operator>/card.md      # 每个算子（或变体族）一份
  operators/<operator>/prompt.md    # 可选：任务 prompt 预填
  contracts/                        # 领域实现契约与指针
```

## overlay 查找顺序

1. 目标项目 `.aiwf/knowledge/operators/<operator>/card.md`
2. 目标项目配置 `knowledge_paths` 中列出的路径（按顺序）
3. 工作流内置 `knowledge/operators/<operator>/card.md`

`scripts/resolve_plugins.py` 会把选中的卡片路径与 `status` 记入 `tasks/<task>/PLUGINS.md` 与 `plugins.lock.json`。

## 卡片状态

| `status` | 含义 | 是否可用于 design |
|---|---|---|
| `draft` | 种子/研究未完成，含开放问题 | 否；先走 `research-operator-card` 并评审标 verified |
| `verified` | 锚点已按本地源码核实，元数据完整 | 是；spec 阶段仍需复核是否 stale |
| `stale` | 上游基线变化，锚点可能过时 | 否；复核更新后重标 verified |

## 新算子接入

1. 复制 `templates/operator-card.md` 到 overlay 的 `operators/<operator>/card.md`，填写已知项与开放问题（`status: draft`）。
2. 发起任务时在 `PROMPT.md` 写 `operator: <name>`；resolver 发现 draft 会提示，走 `research-operator-card` 调研 Flink/实现契约/本地源码。
3. 卡片评审通过后标 `verified`、填 `verified_at`/`source_commit`/`reviewed_by`，再进入 design。
4. 任务结束后由 `update-knowledge-card` 回写新发现的语义、陷阱与验证用例。

## 许可提示

本工程仅提供自有的算子卡模板、摘要与待核实种子；若要从外部项目/文档搬运内容入知识卡或契约，请先确认对应来源的许可与授权并记录出处。
