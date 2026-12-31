---
name: gfv-e2e-dual-run
description: GFV 双跑验证：原生 Flink 与 GlutenFlink 跑同一 SQL/固定输入，changelog 折叠回最终结果集后精确对比
---

# 端到端双跑对比

## 约定

1. 用例与固定输入来自 SPEC/算子卡验证矩阵；每个用例一个 SQL，固定文件系统输入，print sink。
2. 原生 Flink 与 GFV 各跑一遍；作业只有到 FINISHED 才算成功。
3. 输出按 changelog（+I/-U/+U/-D）折叠回最终结果集后精确对比：不允许多行、少行、字段不一致。
4. 证据落项目 `e2e/{sql,data,out,verify}/`，汇总写 `e2e/verify/RESULTS.md`；VERIFY.md 引用路径与结论。
5. 失败记录症状、完整日志、复现步骤、环境、初判分析；不放松精确一致标准。
6. 命令优先使用 `.aiwf/project.md` 的 `e2e_cmd` 或既有技能脚本；集群用完即停。
7. 候选命令与证据要求见 `references/command-candidates.md`；供 `configure-project` 起草项目命令候选时引用。
8. 插件自带脚本 `scripts/e2e.sh` 负责检查 `e2e/sql/*.sql` 前置并委托项目端到端执行脚本 `scripts/gfv_e2e.sh`（或 `scripts/gfv-e2e.sh`）；双跑提交依赖具体集群环境，需要项目按契约实现执行脚本（遍历 SQL，原生/GFV 各跑一遍、作业 FINISHED、changelog 折叠对比并写 `e2e/verify/RESULTS.md`）。GFV 项目安装时 `.aiwf/project.md` 的 `e2e_cmd` 直接指向该插件脚本；项目可在 project.md 改为自己的 `scripts/gfv_e2e.sh` 覆盖。
