---
name: commit-history-guard
description: 按 pr_state 校验提交历史规则：未推送可 amend/fixup，已进入评审只追加不重写，已合并走新分支/PR
---

# 提交历史规则

| `pr_state` | 规则 |
|---|---|
| `not_pushed` | 允许 amend/fixup 到引入问题的 commit；commit 走读原地刷新，重排顺序 |
| `in_review` | 已 review 的 commit 只追加不重写（不 amend/rebase）；本轮未被再看过的中间 commit 可在 push 前合并；上游前进用 merge；推送前 sync fork |
| `merged` | 新分支新 PR；合并后级联按依赖顺序；不重写上游历史 |

## 检查

- [ ] TASK_STATE 中 `pr_state` 与实际状态一致
- [ ] `review-response` 时新增响应 commit 追加在已评审历史之后
- [ ] push 前已通过 action gate 确认（commit 摘要 + diff 统计）
- [ ] 无未经授权的 force push / rebase 已评审分支
