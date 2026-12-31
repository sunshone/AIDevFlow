---
name: finish-retro
description: retro 阶段使用：产出 PR/SUMMARY/RETROSPECTIVE、更新知识卡与插件建议，并按用户确认门处理对外内容
---

# 收尾与复盘

## 步骤

1. 读全部阶段产物与 `TASK_STATE.md`；确认验收已通过、用户门禁 3 已放行（或门禁模式允许）。
2. 产出：
   - `developer/PR.md`：写清“为什么”（问题、方案理由、替代与取舍）、改动、测试证据、检查单；上游 issue/PR 仅起草稿，不自动提交。
   - `architect/SUMMARY.md`：交付内容、设计偏差、遗留问题、后续任务、经验沉淀建议。
   - `RETROSPECTIVE.md`：失误、教训、流程/插件改进建议。
3. 按 active 插件与模式要求收尾：`review-response` 生成回复草稿/PR 描述 diff 并等确认；`feature-removal` 汇总删除清单与兼容声明；`behavior-change` 更新卡片与文档。
4. 调用 `update-knowledge-card`（如有知识更新）。
5. 对外内容（评论/PR 描述/issue）与 push/合并等动作必须过 `action_gates`：全文逐条确认后由用户发布，默认不代发。
6. 归档证据路径；`TASK_STATE.md` 标记关闭并记录最终门禁行。
