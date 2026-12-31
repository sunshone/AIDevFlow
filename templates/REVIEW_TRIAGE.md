# REVIEW_TRIAGE — <task-name>

> `review-response` 必填：逐条检视意见分诊与处置计划。

## 存档与增量

- 拉取来源与时间：
- 存档路径：`upstream/review-response/archive/...`
- 与上轮增量：

## 分诊表

| # | 意见锚点（文件:行/review id） | 原文摘要 | 分类 | 处置计划 | 验证级别 | 状态 |
|---|---|---|---|---|---|---|
| | | | must-fix / decision-needed / evidence-first / wording / suggestion / claim-mismatch | | L1/L2/L3 | |

## 用户裁决（decision-needed）

- 分歧点与选项：
- 用户裁决与依据：
- 对应测试覆盖：

## 验证级别与提交计划

- L1：
- L2：
- L3（仅运行时语义变化）：
- 提交历史规则：`pr_state=in_review` 只追加不重写已评审历史
- push 前确认：<commit 摘要 + diff stat>
