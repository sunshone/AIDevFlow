# AIDevFlow Plugin API

插件用于把阶段规定、限制、经验、检查与工具从内核中剥离。内核只提供挂载点与门禁聚合；插件通过声明式 `plugin.json` 选择自身何时生效。

## 1. 插件目录

```text
plugins/<plugin-id>/
  plugin.json
  SKILL.md                 # 阶段加载的指引（建议 < 12KB）
  references/              # 可选：大段资料，按需读取
  checklists/*.md          # 可选：评审清单
  scripts/*.sh|*.py        # 可选：机器检查或能力脚本
```

## 2. manifest 字段

| 字段 | 必需 | 说明 |
|---|---|---|
| `id` | 是 | 唯一标识，等于目录名 |
| `name` | 是 | 可读名称 |
| `version` | 是 | semver（如 `1.0.0`） |
| `core` | 是 | 兼容内核版本范围，如 `>=1.0 <2.0` |
| `kind` | 是 | `constraint` / `check` / `capability` / `knowledge` / `style` / `operator` |
| `stages` | 是 | 挂载阶段集合，取自 `intake/spec/design/implement/verify/retro` |
| `when` | 是 | 匹配条件，空对象 `{}` 表示始终匹配；可用键：`project`、`tags`、`operator`、`mode`、`change_kind`、`pr_state`、`harness` |
| `skill` | 是 | 相对插件目录的 SKILL.md 路径 |
| `requires` | 否 | 依赖插件 id 列表 |
| `conflicts` | 否 | 冲突插件 id 列表 |
| `checks` | 否 | 检查项数组：`{id, type: script\|checklist, file, stages, severity: blocker\|warn}` |
| `action_gates` | 否 | 强制确认点：`{id, action, confirm}`；未确认不得执行对应动作 |
| `optional` | 否 | 布尔；`true` 表示可选插件（默认启用，但可在 Intake Selection Gate 中由用户取消，prompt 的 `exclude_plugins` 记录）；未标注或 `false` 为必需插件，不可取消 |
| `task_modes` | 否 | 本插件适用的任务模式（如 `feature-new`、`feature-modify`） |
| `stage_policy` | 否 | 按模式的阶段策略：`{"<mode>": {"<stage>": "full\|light"}}` |
| `required_artifacts` | 否 | 本插件要求任务必须产出的额外产物文件名 |
| `references` | 否 | 提供给阶段的资料路径列表 |
| `scripts` | 否 | 插件自带可执行脚本路径列表（如 `scripts/build.sh`）；供项目 wrapper 委托或插件技能调用，安装时随插件复制到 `.aiwf/workflow/plugins/<id>/scripts/` |

## 3. 匹配与解析

`scripts/resolve_plugins.py` 读取项目配置、任务 prompt、可用插件与算子知识包，执行：

1. 校验 manifest 必需字段、`core` 版本范围、`stages` 与 `kind` 合法性、`skill`/检查/引用文件存在。
2. 按 `when` 匹配候选插件（`tags` 取项目 tags ∪ 任务 tags 并集，要求全部命中）。
3. 递归合并 `requires`；若依赖缺失或 `conflicts` 命中任一激活插件则失败。
4. 检索算子知识包：按 knowledge 路径顺序查找 `operators/<operator>/card.md`，在锁文件中记录路径与状态；缺失记为 warning（须先走卡片研究）。
5. 按优先级覆盖同 id 插件：项目 `.aiwf/plugins` > 工作流内置 `plugins/`。
6. 写出 `tasks/<task>/PLUGINS.md`（人读）与 `plugins.lock.json`（机器读取）。

同一配置重复解析必须得到相同结果；所有命中理由与版本记录在锁文件中。同一阶段 `stage_policy` 冲突时，按 `when` 具体度合并：带 `change_kind` 的子类插件策略覆盖通用 mode 插件策略（如 `light` 覆盖 `full`）。

## 3.1 人机选择门（用户门禁 0）

- 任务启动前必须由 `intake_select.py prepare` 生成选择单（AI 默认 + 备选/依据 + 必需/可选插件），经用户显式确认/修改后由 `intake_select.py confirm` 写 `INTAKE_DECISIONS.md/json`。
- `start_task.py`/`new_task.py --decisions` 只接受已确认的 decisions 文件；无确认拒绝建任务。
- 必需插件不可被取消（resolver 对 `exclude_plugins` 中的必需/依赖插件报错）；可选插件可由用户去掉，结果写入 `PLUGINS.md` 与 `plugins.lock.json`（`optional`/`exclude_plugins`）。

## 4. 阶段加载与检查

- 阶段开始时 controller 只加载 core 阶段技能与锁文件中该阶段 active 插件的 `SKILL.md` 及清单引用；未激活插件不进入上下文。
- `scripts/run-checks.sh --task <task> --stage <stage>` 对 active 插件执行该阶段的 script 检查，列出 checklist 路径；结果写 `tasks/<task>/plugins/<id>/`。
- script 检查通过标准：退出码 0；非 0 即失败。环境变量提供 `AIWF_TASK`、`AIWF_PROJECT_ROOT`、`AIWF_STAGE`。
- checklist 检查由 reviewer 按清单逐项确认；任一 `blocker` script 失败或 checklist 未通过，阶段门禁不得 `pass`。
- `action_gates` 在对应动作前由 controller 向用户呈报并落 `USER_GATES.md`；未确认不得执行。

## 5. 允许与禁止

| 允许 | 禁止 |
|---|---|
| 向阶段 brief 追加要求与参考资料 | 改变阶段顺序、跳过阶段或删除核心门禁 |
| 提供 checklist 与脚本检查 | 修改核心产物模板的标题集合与必填字段 |
| 在 `tasks/<task>/plugins/<id>/` 写检查结果 | 自行判定 `pass`、替代 reviewer 签字或绕过用户门禁 |
| 声明 `requires` / `conflicts` / 兼容内核版本 | 访问外部网络、自动提交上游 issue/PR、修改其他插件或既有产物快照 |
| 提出内核/插件新版本建议 | 在内核或领域插件中包含另一领域词（核心文件不含领域名） |

## 6. 示例 manifest

```json
{
  "id": "project-acme-scope-guard",
  "name": "Acme 项目修改范围约束",
  "version": "1.0.0",
  "core": ">=1.0 <2.0",
  "kind": "constraint",
  "stages": ["design", "implement", "verify"],
  "when": { "project": "acme", "tags": ["operator-development"] },
  "requires": [],
  "conflicts": [],
  "skill": "SKILL.md",
  "checks": [
    { "id": "scope-boundary", "type": "checklist", "file": "checklists/scope.md", "stages": ["design", "implement"], "severity": "blocker" }
  ],
  "action_gates": [
    { "id": "pre-push", "action": "git push", "confirm": "展示 commit 摘要与 diff 统计并确认" }
  ]
}
```
