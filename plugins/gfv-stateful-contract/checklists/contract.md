# Checklist: 有状态算子契约对照（blocker）

- [ ] 契约文档路径、基线日期/上游版本已记录；与本地仓库提交核对一致
- [ ] 状态属性（keyed/operator）与 Flink 原生实现源码依据已列出
- [ ] 句柄类型（typed API）与 key 形态/namespace 设计明确
- [ ] 生命周期范式落位：建后端五步、addInput/advance 七步、checkpoint、close
- [ ] 受影响文件仅限允许修改的计划类/算子类/velox4j 镜像/planner 接线
- [ ] 单测矩阵覆盖正常/边界、checkpoint 往返、多流与 key-group（如适用）
- [ ] 风险对照陷阱表与待裁决项已填写；框架核心改动不存在或已授权
