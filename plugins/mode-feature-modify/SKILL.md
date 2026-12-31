---
name: mode-feature-modify
description: feature-modify 模式规则：锁定原任务基线与 pr_state，必填 BASELINE/IMPACT_ANALYSIS，按受控修改与回归执行
---

# feature-modify（功能修改）

## 规则

1. 基线门禁（blocker）：intake 必须锁定 `origin_task`/PR/分支/commit、原产物索引、当前卡片版本与 `pr_state`；产 `BASELINE.md` 与 `IMPACT_ANALYSIS.md`。
2. 原任务快照只读；新结论写本任务目录，并在 `TASK_STATE.origin_task` 链接原任务。
3. `change_kind` 必填；生效子类规则：
   - `review-response`：按 `gfv-review-response`/通用 review-response 插件分诊、验证分级、回复与描述同步；
   - `behavior-change`：先写体现新行为的失败测试，改旧断言需说明；跑回归矩阵；更新文档与卡片；
   - `feature-removal`：先过 `delete-scope` 用户确认门，按删除清单清理引用并补旧行为不存在断言。
4. 提交历史按 `pr_state`：`not_pushed` 可 amend/fixup；`in_review` 只追加不重写已评审提交；`merged` 新分支/PR。
5. 小改可按 active change 插件声明精简 spec/design（`light`），但仍产出同名核心产物与必填章节，不得省略基线/影响/回归。
6. VERIFY 必须包含回归矩阵结果；宣称完成前按 `verify-before-done` 核对当轮证据。

## 检查清单

- [ ] 基线锁定（见 `checklists/baseline.md`）
- [ ] 回归矩阵完成（见 `checklists/regression.md`）
- [ ] 提交历史符合 `pr_state`
- [ ] 对外动作通过 action gate 确认
