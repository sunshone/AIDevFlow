# AIDevFlow

AIDevFlow 是一套面向“算子/领域功能开发”的 AI 开发工作流工程：**固定内核 + 双任务模式 + 声明式阶段插件 + 算子知识包 + harness 适配**。

- 固定内核：`intake → spec → design → implement → verify → retro` 六阶段、角色职责、产物契约、二值门禁、外部动作确认门、状态恢复。
- 双任务模式：`feature-new`（功能新实现）与 `feature-modify`（功能修改：`review-response` / `behavior-change` / `feature-removal`）。
- 阶段插件：规则、限制、经验、检查与工具按 `when` 条件由 `resolve-plugins` 确定性解析，写入任务 `PLUGINS.md` 后加载；内核不出现领域词。
- 算子知识包：`knowledge/operators/<op>/card.md` 提供语义基线与验证矩阵，支持项目 overlay。
- harness 适配：同一套内容可装入 Claude Code / OpenCode / Codex / 通用 Agent 环境。

## 获取代码（下载）

```bash
# 方式 A：从 AIDevFlow 的 git 仓库克隆（将 <repo-url> 换成实际仓库地址）
git clone <repo-url> AIDevFlow
cd AIDevFlow

# 方式 B：当前工作区已有工程，直接进入
cd /root/gfv/AIDevFlow
```

## 安装到目标项目

```bash
# 在 AIDevFlow 工程目录执行（将 /path/to/project 替换为目标项目根）
bash scripts/install.sh --target /path/to/project --harness opencode
# harness 可选：opencode | claude | codex | generic；--link 使用软链安装
```

| 安装写入                                                       | 说明                                                                                                                                                                                                  |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `<目标>/.aiwf/workflow/`                                     | AIDevFlow 工作流工程副本（或 `--link` 软链）                                                                                                                                                        |
| `<目标>/.aiwf/project.md`                                    | 自动探测并写入 `project`（如存在 `repos/{velox,velox4j,gluten,flink}` → `project: gfv`）、`harness`；已有自定义值保留                                                                        |
| `<目标>/.opencode/skills/`、`.opencode/agents/aidev-flow/` | opencode 适配的 core 技能与角色（claude/codex 对应 `.claude/`、`.agents/`）                                                                                                                       |
| `<目标>/AGENTS.md`（或 `CLAUDE.md`）                       | 写入 `<!-- aidevflow:start -->` 入口标记块                                                                                                                                                          |
| 四个命令字段                                                   | GFV 项目直接指向技能插件脚本（`gfv-build-unit-test/scripts/{build,format,test}.sh`、`gfv-e2e-dual-run/scripts/e2e.sh`）；非 GFV 未配置命令指向核心 `command-stub.sh`；不创建 `.aiwf/scripts/` |

安装后进入目标项目体检：

```bash
cd /path/to/project
python3 .aiwf/workflow/scripts/doctor.py --target .
```

- **GFV 项目**：结构/入口/技能/命令接入应通过（0 error）；缺 `repos/` 会给出运行前置 WARN；e2e 用例/执行器属于 verify 阶段前提（`e2e.sh` 与验证 checklist 会在 verify 前检查，未准备会失败），doctor 只做安装与项目配置健康检查。
- **非 GFV 或未探测到命令的项目**：可能提示命令 stub/缺失；可在会话中让 AI 按 `configure-project` 检查项目起草候选并经你确认后写入 `.aiwf/project.md`，或自建项目 `scripts/gfv_*.sh` 后重跑 `python3 .aiwf/workflow/scripts/init_project.py --target . --write` 自动接入。
- 安装完成后**新开 opencode 会话**，按下方“快速开始（自然语言提示词）”发起任务。

## 卸载

```bash
# 默认：彻底移除 AIDevFlow 安装内容与 .aiwf 目录（.aiwf/workflow、project.md、knowledge、intake、plugins）
# 同时移除 core skills/agents 与入口标记块；保留 tasks/、tmp/、e2e/
bash scripts/uninstall.sh --target /path/to/project

# 指定 harness（默认 all：移除所有 harness 下的安装内容）
bash scripts/uninstall.sh --target /path/to/project --harness opencode

# 预览将删除的内容（不改文件）
bash scripts/uninstall.sh --target /path/to/project --dry-run

# 仅移除 workflow/skills/agents/入口块，保留 .aiwf/project.md、knowledge、intake
bash scripts/uninstall.sh --target /path/to/project --keep-data
```

卸载后 `.aiwf` 目录会被删除（使用 `--keep-data` 时仅保留项目配置/知识/选择记录）；`tasks/`、`tmp/`、`e2e/` 仍保留。若入口文件在安装前已有用户内容，卸载只删除 AIDevFlow 标记块并保留用户内容。

## 快速开始（自然语言提示词）

安装完成后，在同一会话或新会话中直接发送：

```text
帮我用 AIDevFlow 为 GFV 开发 windowRank 算子（只做 ROW_NUMBER 变体），按 Flink 1.19 语义，完成后与原生 Flink 对比验证。
```

AI 会自动检查项目状态、生成带 AI 默认项的启动选择单（模式/算子变体/tags/必需可选插件/算子卡处置/执行节奏）。确认方式二选一：

- 在选择单 `INTAKE_CHOICES.md` 末尾的**回复栏**填写你的选择（栏内附填写示例），然后回复 `继续`；
- 或直接用自然语言回复选择或确认：
  - `1` / `使用默认` / `确认全部`：采用 AI 默认项；
  - `改 1=feature-modify；改 4=去掉 personal-style；确认`：逐项修改后确认；
- 回复栏空白或内容无法识别时不建任务，AI 会提示你重新填写；
- 之后在每个门禁/询问处回复：`看 DESIGN`、`现在到哪了`、`继续`、`确认`、`确认，但 X 改成 Y`、`处理 PR #123 的检视意见`、`把某功能去掉`、`修改某行为`、`暂停`。

> 未确认不会创建任务或推进；所有选择与确认落盘审计（`INTAKE_DECISIONS.md/json`、`USER_GATES.md`、`TASK_STATE.md` 等）。AI 内部会调用工作流脚本，无需你手敲命令。

## 目录

| 路径              | 职责                                                                                             |
| ----------------- | ------------------------------------------------------------------------------------------------ |
| `WORKFLOW.md`   | 固定内核：阶段、模式、门禁、角色、插件加载协议、恢复与人工交互                                   |
| `PLUGIN_API.md` | 插件 manifest 字段、允许/禁止的扩展方式、resolver 规则                                           |
| `agents/`       | controller / architect / developer / verifier / reviewer 角色定义                                |
| `skills/`       | 内核技能（与 harness 无关，按阶段加载；含 using-ai-dev-flow、talk-to-aidev）                     |
| `templates/`    | 任务产物模板（核心 + 模式附录）                                                                  |
| `plugins/`      | 内置 mode 插件、修改类插件与领域插件                                                             |
| `knowledge/`    | 算子知识包、实现契约引用与 overlay 说明                                                          |
| `scripts/`      | 选择门（intake_select.py）、start_task/new_task、resolver、检查、门禁执行、安装、brief/diff 工具 |
| `adapters/`     | 各 harness 入口片段、工具映射、可选 SessionStart hook                                            |
| `profile/`      | 个人风格偏好与目标项目配置模板                                                                   |
| `tests/`        | L1 自检与激活矩阵测试                                                                            |

## 任务模式与示例

| 模式               | change_kind         | 场景                         | 典型插件                                        |
| ------------------ | ------------------- | ---------------------------- | ----------------------------------------------- |
| `feature-new`    | —                  | 首次实现某算子或新变体       | mode-feature-new + 算子知识包 + 领域约束插件    |
| `feature-modify` | `review-response` | 处理 PR 检视意见             | gfv-review-response + action gates + 历史只追加 |
| `feature-modify` | `behavior-change` | 修改已实现算子功能/语义/选项 | change-behavior-update + 回归矩阵               |
| `feature-modify` | `feature-removal` | 去除某功能/变体/选项         | change-feature-removal + 删除清单 + 用户确认门  |

任务 prompt 使用 `templates/PROMPT.md` 的 frontmatter 声明 `mode` / `change_kind` / `operator` / `tags` / `pr_state`，正文写目标/验证/验收/补充四要素。示例见 `knowledge/operators/rank/card.md` 与 `knowledge/operators/window-rank/card.md`。

## 许可与内容来源

本工程为工作流骨架与示例内容；若复用第三方内容/文档需自行确认许可并保留相应声明。
