# Checklist: 回归矩阵已执行（blocker）

- [ ] `VERIFY.md` 的回归矩阵覆盖 IMPACT_ANALYSIS 中所有受影响测试/组件
- [ ] 每条回归项有命令、结果与证据路径
- [ ] 新增/修改测试在改前失败或复现、改后通过
- [ ] `behavior-change`：旧断言修改有说明；新行为测试已加入
- [ ] `feature-removal`：旧行为不存在断言与引用清理证据齐全
- [ ] `review-response`：按 L1/L2/L3 分级执行并跟踪 CI
- [ ] 失败项已记录现场并经裁决，无未豁免失败
