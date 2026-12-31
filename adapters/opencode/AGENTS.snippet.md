# OpenCode 入口片段

`scripts/install.sh --harness opencode` 会把带标记块写入 `AGENTS.md`，并把内核技能/角色复制到 `.opencode/skills/` 与 `.opencode/agents/aidev-flow/`。

```markdown
<!-- aidevflow:start -->
## AIDevFlow (opencode)
- 开工先读：`.aiwf/workflow/skills/using-ai-dev-flow/SKILL.md`
- 固定流程与门禁：`.aiwf/workflow/WORKFLOW.md`；插件接口：`.aiwf/workflow/PLUGIN_API.md`
- 项目配置：`.aiwf/project.md`；任务目录：`tasks/<task>/`
- 新建任务（用户门禁0）：先用 `intake_select.py prepare` 生成带 AI 默认项的选择单并呈报用户，用户确认后 `intake_select.py confirm`，再 `start_task.py --name <task> --decisions .aiwf/intake/<task>/INTAKE_DECISIONS.json`
- 阶段 brief：`bash .aiwf/workflow/scripts/task-brief.sh tasks/<task> <stage>`
- 插件检查：`bash .aiwf/workflow/scripts/run-checks.sh --task tasks/<task> --stage <stage>`
- 规则：先读 `TASK_STATE.md` 与 `PLUGINS.md`；按阶段加载 active 插件；门禁二值签字；外部动作先确认。
<!-- aidevflow:end -->
```
