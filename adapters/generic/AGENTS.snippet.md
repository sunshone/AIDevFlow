# 通用 Agent 入口片段

任何支持读取项目说明文件或人工指令的 Agent 环境均可使用：

1. 安装：`bash scripts/install.sh --target <project> --harness generic`。
2. 每次会话先读 `.aiwf/workflow/skills/using-ai-dev-flow/SKILL.md`、`tasks/<task>/TASK_STATE.md`、`tasks/<task>/PLUGINS.md`。
3. 按 `WORKFLOW.md` 阶段推进；无子代理时内联执行；无 Skill 工具时读文件；无 hook 时手动重读。
4. 运行脚本：`new_task.py`、`task-brief.sh`、`run-checks.sh`、`review-package.sh`。
