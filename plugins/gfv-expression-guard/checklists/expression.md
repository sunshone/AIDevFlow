# Checklist: GFV 表达式约束（blocker）

- [ ] 运行时实现/注册位于 `velox/functions/flinksql/` 下，命名空间正确
- [ ] 未复用 spark/presto 注册作为运行时路径
- [ ] 复用既有 velox 库/类的结论有来源；自写原因写明
- [ ] 未修改任何既有表达式实现（仅新增文件/条目/重载）
- [ ] 签名显式覆盖支持类型；flinksql 单测覆盖类型矩阵与 NULL/边界
- [ ] planner 映射条目已添加/修改；单条 SQL 端到端冒烟通过
