# Checklist: GFV 评审门禁（blocker）

- [ ] 格式机器检查结论已取到且通过；日志路径写入评审报告
- [ ] diff 未超 SPEC/DESIGN 范围；框架核心文件未改（或已显式授权并单列验证边界）
- [ ] 状态实现与设计选型一致（keyed/operator 不互换）
- [ ] 单测覆盖设计矩阵的正常与边界路径；缺测试已拦
- [ ] IMPLEMENTATION 与代码/测试结果逐项一致；VERIFY 引用当轮证据
- [ ] 产物标题结构对照模板、排版合规
- [ ] 所有插件 blocker 检查汇总并给出结论
