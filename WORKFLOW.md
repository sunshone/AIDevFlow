# AIDevFlow Logical Workflow (Fixed Kernel)

> 固定内核只定义阶段顺序、角色、产物契约、门禁协议、状态恢复与人工交互。所有项目/领域/阶段的规则、限制、经验、检查与工具均来自插件与算子知识包；内核不得出现具体项目或算子名称。

## 1. 阶段与模式

固定六阶段：`intake → spec → design → implement → verify → retro`。

| 模式 `mode` | 用途 | 子类型 `change_kind` |
|---|---|---|
| `feature-new` | 功能新实现（首次实现算子/变体/能力） | — |
| `feature-modify` | 功能修改（既有实现上的受控增量或删减） | `review-response` / `behavior-change` / `feature-removal` |

模式在任务 `PROMPT.md` 中显式声明；`feature-modify` 必须声明 `change_kind`。新模式由 AI 在自然语言入口分析后给出默认建议，但**必须经过用户门禁 0 人机选择确认**后才写入 `PROMPT.md`/`PLUGINS.md`。

## 1.1 用户门禁 0：Intake Selection Gate（强制）

任何新任务在创建前必须完成本门禁，禁止无人工确认自动决定模式、算子/变体、插件集合、知识卡处置或执行节奏：

1. 用户自然语言 → `talk-to-aidev` 分析意图并提取候选字段；
2. `scripts/intake_select.py prepare` 生成选择单（`.aiwf/intake/<task>/INTAKE_CHOICES.md/json`）：每项含 AI 默认建议、备选项、依据与影响；激活插件区分“必需（不可取消）/可选（默认启用可去掉）”；
3. 必须把选择单完整呈报给用户并等待显式选择/确认。选择单末尾带“回复栏”与填写示例，用户可填写回复栏后回复“继续”（由 `confirm --from-choices` 读取并解析），也可直接在会话中回复（允许“1/使用默认/确认全部”或逐项修改）；两种方式都使用时以回复栏为准。回复栏空白或无法识别时不得建任务，不得回落到 AI 默认；
4. 用户答复后由 `scripts/intake_select.py confirm` 校验选择（必需插件不可取消、模式/change_kind/pr_state 合法、`feature-modify` 必填 `origin_task`、变体必须属于算子卡候选且唯一、draft/stale 卡处置必须为 `research`）并写 `INTAKE_DECISIONS.md/json`（含用户原文、`variant`、`card_disposition`、`execution_rhythm`）；
5. 只有持已确认的 `INTAKE_DECISIONS.json`，才允许调用 `scripts/start_task.py --decisions ...`（或 `new_task.py --decisions ...`）创建任务并运行 resolver。

约束：未答复/取消 → 不创建任务、不推进；用户中途改模式/范围/算子 → 重新打开用户门禁 0 并记录原因；自然语言与选择项不得移除必需 blocker 插件、核心门禁或 `action_gates`。

## 2. 角色

| 角色 | 职责 | 禁止 |
|---|---|---|
| controller | 读 `PLUGINS.md` 与 `TASK_STATE.md`，按阶段派发/内联执行，汇总门禁，维护状态 | 不替代 reviewer 签字，不跳过门禁 |
| architect | 产出 SPEC/DESIGN/SUMMARY，处理阶段内决策记录 | 不写产品代码，不编造来源 |
| developer | 按设计实现、构建、格式、单测、IMPLEMENTATION、PR | 不越设计范围；修改范围由插件检查 |
| verifier | 分层验证、证据记录、失败现场分析 | 不把失败归因既有/环境就放行 |
| reviewer | 每道评审二值签字，聚合插件 blocker 检查 | 只指问题不打补丁，不自行修改产物 |

宿主支持子代理时，阶段/评审派全新子代理并以文件交接；不支持时同会话内联执行，但仍按角色职责与检查清单自检。

## 3. 门禁协议

- 核心评审产物只接受 `pass` / `fail`；`fail` 必须给出可执行意见与归属（spec/design/implement/verify/docs）。
- 插件检查分 `blocker` 与 `warn`：任一 `blocker` 失败即该阶段门禁 `fail`；`warn` 不阻断但必须记录。
- 门禁模式由 profile 决定（`strict` / `standard` / `fast`），模式插件与任务 prompt 可声明更严要求，不可放宽内核门禁。
- 用户门禁 0（选择门）在任务创建前必须确认；用户门禁 1/2/3 在产物与插件检查完成后触发；对外部副作用动作（推送、发布、删除）必须执行插件声明的 `action_gates`，确认原文落 `USER_GATES.md`/`INTAKE_DECISIONS.md`。

| 门禁模式 | 用户门禁 1（design 后） | 用户门禁 2（implement 后） | 用户门禁 3（verify 后） |
|---|---|---|---|
| strict | 必需 | 必需 | 必需 |
| standard | 必需 | 报告，插件 blocker 或用户要求时升级为必需 | 必需 |
| fast | 必需 | 报告 | 报告 |

## 4. 阶段契约

| 阶段 | 核心输入 | 核心输出 | 退出条件 |
|---|---|---|---|
| intake | 自然语言分析结果、项目配置、profile、选择单与用户确认 | `INTAKE_DECISIONS.md/json`、`PROMPT.md`、`PLUGINS.md`、`plugins.lock.json`、`TASK_STATE.md`、`PROGRESS.md` | 用户门禁 0 已确认；resolver 成功；必需插件与产物要求确定；模式插件已激活 |
| spec | 模式/插件规则、算子卡（若指定）、来源材料 | `architect/SPEC.md`、`reviewer/SPEC_REVIEW.md` | reviewer 签 `pass`；所需 checklist 通过 |
| design | SPEC、插件规则与知识 | `architect/DESIGN.md`、`reviewer/DESIGN_REVIEW.md` | reviewer 签 `pass` + 用户门禁 1 放行 |
| implement | DESIGN、模式要求 | 代码改动、`developer/IMPLEMENTATION.md`、`reviewer/CODE_REVIEW.md`、`commits/` | 代码评审 `pass` + 插件 blocker 通过 + 用户门禁 2（按模式） |
| verify | IMPLEMENTATION、验收标准、验证矩阵 | `verifier/VERIFY.md`、`reviewer/RESULT_REVIEW.md`、证据路径 | reviewer 签 `pass` + 用户门禁 3（按模式） |
| retro | 全部阶段产物 | `developer/PR.md`、`architect/SUMMARY.md`、`RETROSPECTIVE.md`、知识卡/插件更新 | 产物归档；TASK_STATE 关闭 |

`stage_policy` 允许 `full` / `light`：`light` 仍产出同名核心产物与必填章节，只允许精简内容；不得跳过阶段。

## 5. 产物与状态契约

- `tasks/<task-name>/` 产物是唯一事实来源；口头结论不落产物即不存在。
- `TASK_STATE.md` 是唯一恢复锚点，记录当前阶段、下一步、门禁轮次、`pr_state`（`not_pushed` / `in_review` / `merged`）与 `origin_task`（修改类任务）。
- `PROGRESS.md` 为阶段内心跳，时间戳必须取 `date '+%F %T'` 实测输出；派发前先落一行（交给谁、预期产物）。
- `USER_GATES.md` 逐条追加用户决策点与答复原文；未确认不得执行对应动作。
- 产物模板的 H1/H2 标题集合固定；阶段产物与标题结构由 `python3 scripts/check.py artifacts --task <task> --stage <stage>` 校验（必需产物缺失、H1/H2 不符即 fail）；返工原地刷新同名产物，轮次历史只追加在 `TASK_STATE.md` 门禁行。
- 插件输出只写 `tasks/<task>/plugins/<plugin-id>/`，由评审报告引用，不混入核心模板字段。
- `tmp/<task>/logs/` 只放命令/作业日志，可清理，不作门禁依据。

## 6. 插件加载与门禁聚合

1. `intake`：先由用户门禁 0 确认的选择单生成 `INTAKE_DECISIONS.md/json`，再运行 `scripts/start_task.py --decisions ...` 生成 `PROMPT.md` 并调 `scripts/resolve_plugins.py` 生成 `PLUGINS.md` 与 `plugins.lock.json`（必需插件不可取消，可选插件按用户选择排除，prompt 的 `exclude_plugins` 记录取消项）。
2. 每阶段开始：controller 生成/读取阶段 brief，加载 core 阶段技能与 active 插件在该阶段的 `SKILL.md`、checklists、references、scripts 引用；未激活插件不进入上下文。
3. 阶段产出：owner 写核心产物；插件检查结果写 `tasks/<task>/plugins/<id>/<stage>-*.md`。
4. 门禁聚合：reviewer 做结构对照与核心评审；`python3 scripts/check.py artifacts --task <task> --stage <stage>` 校验必需产物与模板标题结构，`scripts/run-checks.sh --task <task> --stage <stage>` 执行插件 script 检查并列出 checklist；任一 blocker 失败、产物结构不符或 checklist 未通过即门禁 fail。
5. 未通过按归属返工：spec/design 返工原阶段，implement/verify 失败回 implement；禁止跳阶段与跳用户门禁。

## 7. 模式差异要点

- `feature-new`：必须先有算子知识卡（缺失/草稿/过期先走 card 研究并标 `verified`）；完整 SPEC/DESIGN；TDD 新功能；新增验证 + 回归。
- `feature-modify`：intake 锁定 `origin_task`/PR/分支/commit 基线与 `pr_state`；必填 `BASELINE.md` 与 `IMPACT_ANALYSIS.md`；必须执行回归矩阵；原任务快照只读，新结论写本任务。
- `review-response`：意见逐条分诊；`decision-needed` 交用户裁决；`pr_state=in_review` 时已评审 commit 只追加不重写；推送前与对外发布前必须通过 `action_gates`。
- `behavior-change`：先锁定当前行为与目标行为差异，先写体现新行为的测试再改，跑相关旧测试与验证矩阵，更新文档与知识卡。
- `feature-removal`：删除清单覆盖代码/测试/配置/注册/映射/文档/卡片/兼容声明；删除前必须用户显式确认范围；grep 无悬空引用；补旧行为不存在的断言。

## 8. 人工交互与停止条件

- 用户交互发生在当前主会话；答复原文追加到 `USER_GATES.md`，入口选择追加到 `INTAKE_DECISIONS.md`。
- 用户门禁 0 未确认不得创建任务或进入阶段；模式/范围/插件变更需重新走选择门。
- 停止并询问用户的条件：不可逆或破坏性操作；安全敏感动作；工作区外副作用（合并、推送、发布、删除）；计划不可行或每步都只能靠猜；语义分歧未裁决；插件 blocker 无法解决；修复轮次超上限。
- 执行节奏取自 `INTAKE_DECISIONS`/`plugins.lock.json`：`auto_until_gates` 阶段内连续执行，只在固定用户门禁与停止条件暂停；`confirm_each_stage` 在每个阶段评审通过后暂停，等待用户确认再进入下一阶段（固定用户门禁与 `action_gates` 仍不可省略）。
- 其余阶段内连续执行，不逐任务请示；歧义由 controller 记录 `Ruling` 并继续（涉及用户决策类型的歧义除外）。

## 9. 跨阶段回退

| 触发 | 回退 |
|---|---|
| spec 评审 fail | 回到 spec 修订（原地刷新，重审） |
| design 评审 fail 或用户门禁 1 异议 | 回到 design 修订 |
| 代码评审 fail、验证失败、验收失败 | 回到 implement 修复；修复后重过代码评审与验证 |
| 修改类发现基线/范围错误 | 回到 spec/design 修正 `BASELINE.md`/`IMPACT_ANALYSIS.md` |

禁止：评审未通过进入下一阶段；跳过用户门禁；把编译通过当验证通过；在 `feature-removal` 未确认删除范围时执行删除；在 `pr_state=in_review` 重写已评审提交历史。

## 10. 上下文与恢复

- 入口先读 `skills/using-ai-dev-flow/SKILL.md`；压缩/新会话后先读 `TASK_STATE.md` → `PLUGINS.md` → 当前阶段产物恢复。
- 产物与阶段 brief 用文件路径交接；派发子代理不粘贴会话历史，只给 brief、产物路径、约束与插件检查清单。
- 内核技能与插件内容可被压缩截断，因此每阶段重读当前阶段技能与 brief。
