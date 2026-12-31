# Checklist: GFV 修改边界（blocker）

- [ ] DESIGN 受影响文件表只列允许修改的计划类/算子类/velox4j 镜像/planner 接线
- [ ] 未修改算子基类、状态后端/句柄、RowContainer、serde 基础设施、通用工具
- [ ] 未修改 `experimental/stateful` 之外的 velox 原生代码
- [ ] 未新增/修改/删除框架既有 API 或接口签名
- [ ] 范围只含一个算子变体；同族其他变体列 SPEC 范围外
- [ ] 状态选型与 Flink 原生一致，有源码依据；偏离已进待裁决项并获用户确认
- [ ] diff 范围与 DESIGN 一致，无超范围文件
