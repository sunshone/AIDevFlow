# Tool Mapping — Codex

| 技能动作 | Codex 工具/方式 |
|---|---|
| 派发子代理 | `spawn_agent`（需多代理能力；不可用则内联） |
| 加载技能 | 原生 skills 目录或读 `.agents/skills/<name>/SKILL.md` |
| 读/写/改文件 | 原生文件工具或 shell |
| 跑命令 | shell |
| 任务跟踪 | 计划文件/TODO.md |

无子代理工具时降级为内联执行；不编造 `Task` 调用。
