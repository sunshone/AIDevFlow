# Tool Mapping — Claude Code

| 技能动作 | Claude Code 工具 |
|---|---|
| 派发子代理 | `Agent`（前台等待；不用后台任务） |
| 加载技能 | `Skill`（或直接读 `.claude/skills/<name>/SKILL.md`） |
| 读文件 | `Read` |
| 写/改文件 | `Write` / `Edit` |
| 跑命令 | `Bash` |
| 任务跟踪 | `TodoWrite` |

无对应工具时按 `WORKFLOW.md` 降级：不编造工具名，内联执行并在产物记录降级。
