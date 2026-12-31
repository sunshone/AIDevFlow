# Codex / 通用入口片段

`scripts/install.sh --harness codex` 会把内核技能复制到 `.agents/skills/` 并写入 `AGENTS.md` 标记块；`--harness generic` 只写 `AGENTS.md`，技能由 `.aiwf/workflow/skills/` 直接读取。

- 无子代理工具时按 `WORKFLOW.md` 降级为同会话内联执行，仍产出全部产物并运行检查。
- 无 Skill 工具时直接读 `.aiwf/workflow/skills/using-ai-dev-flow/SKILL.md`。
- 无 SessionStart hook 时依赖入口规则 + `TASK_STATE.md` 恢复；压缩/新会话后先重读入口与状态文件。
