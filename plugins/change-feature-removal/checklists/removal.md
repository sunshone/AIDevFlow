# Checklist: 功能去除清单（blocker）

- [ ] `REMOVAL_CHECKLIST.md` 存在且已填全
- [ ] 删除范围已获用户显式确认（USER_GATES 记录 `delete-scope` 原文）
- [ ] 代码/测试/注册/映射/配置/文档/知识卡逐类列出处理方式
- [ ] 调用方/依赖方检查完成，明确保留行为与接口
- [ ] grep 引用清理证据 + 构建结果 + 旧行为不存在断言
- [ ] 废弃/兼容说明已写入 PR 与 SUMMARY
