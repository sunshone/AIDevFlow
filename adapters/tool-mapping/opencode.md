# Tool Mapping — OpenCode

| 技能动作 | OpenCode 工具 |
|---|---|
| 派发子代理 | `task`（`subagent_type`/`agent` 按当前版本；前台等待） |
| 加载技能 | 原生 `skill` 工具（裸名）或读 `.opencode/skills/<name>/SKILL.md` |
| 读文件 | `read` |
| 写/改文件 | `apply_patch` 或 `write` / `edit` |
| 跑命令 | `bash` |
| 搜索 | `grep` / `glob` |
| 任务跟踪 | `todowrite`（若可用，否则写计划/TODO.md） |

无对应工具时内联执行并记录降级。
