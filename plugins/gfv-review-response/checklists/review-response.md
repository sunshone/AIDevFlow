# Checklist: 检视意见响应覆盖（blocker）

- [ ] 本轮 reviews/行级/会话评论已拉取并存档；与上轮 diff 增量明确
- [ ] 每条新意见有分诊分类与处置计划（must-fix/decision-needed/evidence-first/wording/suggestion/claim-mismatch）
- [ ] decision-needed 已获用户裁决并记录；对应测试覆盖
- [ ] 每条修复有 commit 引用；L1 编译+格式、L2 单测、L3 双跑按影响级别执行并留证据
- [ ] 已 review 提交未被 amend/rebase；历史规则检查通过
- [ ] 回复草稿逐条覆盖全部意见，引用 commit；外发前已逐条确认
- [ ] PR 描述与实现/claim 一致；旧版快照留存（如有大改）
- [ ] push 前确认与发布确认已落 USER_GATES
- [ ] 合并后级联与跨分支检查完成（如适用）
