# Checklist: 提交历史合规（blocker）

- [ ] `TASK_STATE.md` 记录 `pr_state` 且与基线一致
- [ ] `pr_state=in_review`：未 amend/rebase 任何已评审 commit；新响应仅为追加 commit
- [ ] 本轮中间 commit 只在 push 前整理，不触碰已评审历史
- [ ] 上游基线前进时使用 merge（维护者明确要求才 rebase）
- [ ] push 前已通过 `pre-push` action gate 并记录 USER_GATES
- [ ] 无未授权 force push
