# Changelog

## 1.1.0

- 启动选择单（`INTAKE_CHOICES.md`）新增“回复栏”与填写示例：用户填写 `reply:` 后在会话回复“继续”即可确认，也可继续直接在会话中回复。
- `intake_select.py confirm` 新增 `--from-choices`：从选择单回复栏读取并解析用户选择（`使用默认` / `取消` / `改 N=值`），原文记入 `INTAKE_DECISIONS`；回复栏空白或无法识别时拒绝确认，不回落到 AI 默认。
- 同步 `talk-to-aidev`、`using-ai-dev-flow` 技能说明与 `WORKFLOW.md`、`README.md`、`QUICKSTART.md`；L1 自检新增回复栏用例。

## 1.0.0

- 初始搭建 AIDevFlow：固定六阶段内核、双任务模式（feature-new / feature-modify）、声明式阶段插件与 resolver、算子知识包 overlay、任务模板与门禁协议、harness 适配与 L1 自检脚本。
