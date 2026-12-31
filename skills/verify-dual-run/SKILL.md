---
name: verify-dual-run
description: verify 阶段使用：按验收标准执行分层验证（单测/端到端双跑/回归/性能），记录证据与失败现场
---

# 验证（verify-dual-run）

## 步骤

1. 读 SPEC 验收标准、DESIGN 测试策略、`PLUGINS.md` 中 verify 阶段 active 插件规则、`IMPLEMENTATION.md`。
2. 执行分层验证：
   - 单测：按项目配置/插件命令跑全部相关套件并记录结果；
   - 端到端：按插件要求（如双跑对比：两端同 SQL/输入，changelog 折叠回最终结果集后精确对比；作业 FINISHED 才算成功）；
   - 回归：受影响共享组件与既有用例；`behavior-change` 跑回归矩阵；`feature-removal` 验证旧行为不存在且无悬空引用；
   - 性能（如适用）：按插件指标与固定基准。
3. 每条命令记录：命令、退出码、关键输出、日志路径；证据落 `e2e/` 或配置路径。
4. 失败必须记录：症状、完整错误日志路径、复现步骤、环境、初判分析；不归因环境就放行；由 controller/用户裁决例外并记录。
5. 写 `verifier/VERIFY.md`：覆盖声明、结果表、失败现场、结论 `pass`/`fail`；交 reviewer 做结果评审。
6. 宣称完成前执行 `verify-before-done` 核对当轮证据。

## 禁止

- 不修改产品代码；不放松精确一致标准；不把编译通过当作验证通过。
