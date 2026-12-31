# 多仓依赖级联（摘要）

链条：velox（上游/ fork） ─velox-ref.txt / velox-ref-hash.txt─▶ velox4j ─CI pin─▶ gluten。

## 触发矩阵

| 事件 | velox4j 动作 | gluten 动作 |
|---|---|---|
| velox 分支新增 commit（PR 未合并） | 更新 velox-ref.txt 与 hash 为 fork 分支新头 | 更新 CI pin 为 velox4j 新 commit |
| velox PR 合并上游 | ref 指上游合并头；仓 URL 从 fork 切回上游；用上游 codeload 重算 hash | 等待，不做 pin 跳变 |
| velox4j PR 合并上游 | — | clone 行切回上游分支 + pin 指合并头 |

## 要点

- 中间态：velox4j 的 pin PR 仍在检视时，其头会移动；不要为每个 velox4j commit 更新 gluten，等合并后一次切到上游终态。
- hash 约束：codeload zip 只对已 push 的 commit 存在；顺序固定：先 push velox → 算 hash → 更新 velox4j → 再更新 gluten pin。
- 跨分支：任一仓合并后检查其他在途分支是否与前进后的上游分叉；受影响分支用 merge 同步以保护评审锚点。
- 具体命令与文件路径以项目当前仓库为准，修改前先核对（不同基线可能已变更）。
