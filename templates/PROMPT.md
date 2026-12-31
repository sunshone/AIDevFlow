---
task: <task-name>
mode: feature-new            # feature-new | feature-modify
change_kind:                 # feature-modify 必填：review-response | behavior-change | feature-removal
operator: <operator-name>    # 可选；用于选择 knowledge/operators/<operator>/card.md
tags: [operator-development]
pr_state: not_pushed         # not_pushed | in_review | merged
origin_task:                 # feature-modify 填原任务名/目录或 PR 编号
---

# 任务 prompt — <task-name>

- 目标：<一句话说明要完成什么>
- 验证：<如何验证：SQL/用例/对比基线/命令>
- 验收：<可判定的验收标准：正确性、不回归项、状态/性能约束>
- 补充：<相关来源、约束、变体选择、知识卡路径、范围外说明>
