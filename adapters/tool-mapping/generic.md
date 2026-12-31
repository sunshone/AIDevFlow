# Tool Mapping — Generic

| 技能动作 | 通用方式 |
|---|---|
| 派发子代理 | 若宿主支持子代理则前台派发；否则内联 |
| 加载技能 | 读 `.aiwf/workflow/skills/<name>/SKILL.md` |
| 读/写/改文件 | 宿主文件工具 |
| 跑命令 | 宿主 shell 工具 |
| 任务跟踪 | `tasks/<task>/TASK_STATE.md` + 计划文件 |

所有动作只用宿主真实存在的能力；缺失时在产物中记录降级，不编造工具名。
