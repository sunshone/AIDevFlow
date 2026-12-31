# Checklist: 端到端双跑验证（blocker）

- [ ] 用例清单覆盖 SPEC/算子卡验证矩阵；每用例一个 SQL + 固定输入
- [ ] 原生 Flink 与 GFV 两端均运行到 FINISHED
- [ ] 输出按 changelog 折叠回最终结果集后精确对比一致
- [ ] 回归：已映射相关代表性用例保持一致
- [ ] 证据路径 `e2e/{sql,data,out,verify}` 与 `RESULTS.md` 已更新且被 VERIFY 引用
- [ ] 失败现场（如有）完整记录并经裁决
- [ ] 集群/作业资源已清理
