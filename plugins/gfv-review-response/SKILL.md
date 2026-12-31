---
name: gfv-review-response
description: GFV PR 检视意见响应：拉取存档→分诊→修复→分级验证→追加提交→回复与 PR 描述同步→合并后级联；对外动作逐条人工确认
---

# GFV PR 检视意见响应

本插件封装 GFV PR 检视意见响应的工作流与规则摘要。

## 纪律

1. 对外内容不确认不发布：回复/PR 描述/issue 评论全文逐条展示、逐条确认后发布；默认用户手动贴，agent 代发需明确授权。
2. 已 review 的 commit 只追加不重写；跨轮追加，轮内未再被看的中间 commit 可在 push 前整理；上游前进用 merge。
3. 语义分歧交用户决策（`decision-needed`），agent 不自行拍板；实证类意见先实验后回复。
4. claim 与实现必须一致；描述/回复/代码同步。
5. 过程记录落 `tasks/<task>/upstream/review-response/{archive,replies,descriptions}/`。

## 阶段

- 阶段 0：访问与凭证检查（只读查询匿名可用；CI/高频需凭证）。
- 阶段 1：拉取 reviews/行级/会话评论并存档；与上轮存档 diff 只呈现增量（脚本 `scripts/pull-reviews.sh`）。
- 阶段 2：逐条分诊 `must-fix` / `decision-needed` / `evidence-first` / `wording` / `suggestion` / claim 不符，写入 `REVIEW_TRIAGE.md`。
- 阶段 3：修复与验证分级——L1 编译+格式必做；L2 单测本地全绿才推送；L3 仅运行时语义变化时双跑 e2e。
- 阶段 4：提交与推送——只追加已评审历史；push 前 action gate 确认 commit 摘要 + diff stat；推送后跟踪 CI。
- 阶段 5：回复草稿落 `replies/`，按 `references/reply-conventions.md`。
- 阶段 6：PR 描述同步（claim 一致性校验），旧版留 `.old.md` 快照。
- 合并后：按 `references/dependency-cascade.md` 做 velox → velox4j → gluten 级联与跨分支检查。

## 人工确认门

- `decision-needed`：用户裁决写入 USER_GATES。
- `pre-push`：展示 commit 摘要 + diff 统计并确认。
- `external-publish`：回复/描述/评论全文逐条确认后发布；默认用户手动发布。
