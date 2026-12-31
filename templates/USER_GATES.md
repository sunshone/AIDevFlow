# USER_GATES — <task-name>

> 用户门禁与 action_gates 决策点及答复原文的逐轮追加记录。未确认不得执行对应动作。

## 呈报要求

- 材料清单：受审产物全文入口（路径/阅读顺序或 inline）。
- 决策点：每条含 决策内容（可判定取值）、依据来源、归属阶段、确认/异议选项。
- 逐条交互；用户答复原文追加；末问：产物整体是否认可、是否放行下一阶段。

## 记录

### 用户门禁 0 — Intake Selection Gate（任务创建前，必填）

- 选择单：`PLUGINS.md` / `.aiwf/intake/<task>/INTAKE_CHOICES.md` / `INTAKE_DECISIONS.md`
- 用户答复原文：<逐项选择、修改或“使用默认/确认全部”原文>
- 最终选择摘要：<mode/operator/variant/tags/plugins；必需插件不可取消>

### <日期> — <门禁/动作 id>

- 决策点 1：<内容>｜依据：<产物章节>｜归属：<阶段>｜答复：<确认/异议原文>
- 末问（整体认可/放行）：<答复原文>
