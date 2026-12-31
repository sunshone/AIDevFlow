---
name: implement-tdd
description: implement 阶段使用：按已通过设计做 TDD 实现、构建/格式/单测、更新 IMPLEMENTATION、遵守提交历史与插件规则
---

# 实现（TDD）

## 铁律

- 无失败测试不写/不改生产代码；删除先于测试写出的代码。例外（原型/生成代码/配置）需用户明确同意。
- 构建/格式/测试命令取自 `.aiwf/project.md` 或 active capability 插件；不得手改命令绕过检查。
- 不修改设计范围外文件与框架核心（由 active 插件检查）；不得把编译通过当作验证通过。

## 步骤

1. 读 DESIGN、`PLUGINS.md` 中 implement 阶段 active 插件规则、TEST 策略；读 `TASK_STATE.pr_state`。
2. 为本次行为先写失败测试并运行确认因功能缺失而失败（记录 RED 输出）。
3. 最小实现转 GREEN，重构保持绿；运行相关测试与格式检查；日志写 `tmp/<task>/logs/`。
4. `feature-modify`：
   - `behavior-change`：先写体现新行为的失败测试，改旧断言需说明；
   - `feature-removal`：删除实现/注册/映射/测试/文档，补“旧行为不再存在”的断言，grep 无悬空引用；
   - `review-response`：按分诊修复；`in_review` 只追加 commit，不 amend/rebase 已评审历史；推送/发布前等 action gate。
5. 更新 `developer/IMPLEMENTATION.md`：改动、偏差、行为变化、测试命令/结果、日志路径、提交记录、插件自查。
6. 准备 `developer/PR.md` 与 commit 走读（若 profile/插件要求）。
7. 交 reviewer 代码评审；`fail` 后按归属修复并重审；评审通过后按门禁模式进入用户门禁 2。

## 输出

- 代码改动、`developer/IMPLEMENTATION.md`、`reviewer/CODE_REVIEW.md`、`commits/`（按需）、日志与检查结果。
