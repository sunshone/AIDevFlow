# INTAKE_DECISIONS — <task-name>

> 用户门禁 0（Intake Selection Gate）记录。任务创建前必须由用户显式选择/确认 AI 默认项或修改项；未确认不得创建任务与推进。

## 确认信息

- status：`confirmed`
- confirmed_at：<YYYY-MM-DD HH:MM:SS>
- 用户原始答复（原文）：

```text
<用户回复原文>
```

## 最终选择

| 项 | 值 |
|---|---|
| 模式 | <feature-new / feature-modify / change_kind> |
| 算子 / 变体 | <operator / variant> |
| 卡片处置 | <research / ready / none> |
| 项目 / tags | <project / tags> |
| pr_state / origin_task | <not_pushed / in_review / merged / origin> |
| 执行节奏 | <auto_until_gates / confirm_each_stage> |
| 必需插件 | <列表> |
| 可选插件（已启用） | <列表> |
| 取消的可选插件 | <列表或无> |

## 相对 AI 默认的修改

- <无 / 逐项列出 from → to>

## 提示

- <算子卡 draft/缺失等提醒；无则写无>
