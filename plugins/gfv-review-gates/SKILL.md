---
name: gfv-review-gates
description: GFV 评审门禁检查：格式机器结论、修改范围合规、状态实现合规、单测覆盖、文档同步与结构排版
---

# GFV 评审门禁检查

评审时逐项核对 `checklists/gates.md`，把结论写入 `reviewer/*_REVIEW.md` 的插件检查汇总表并引用证据路径。

- 格式：代码评审先取格式机器检查结论，违规即 fail，报告引用日志路径；格式问题不进入人工深审。
- 范围：diff 对照 SPEC/DESIGN 受影响清单；超范围或触及框架核心即必改（除非 SPEC 显式授权并单列验证边界）。
- 状态实现：以 operator state 替代设计选定 keyed state 即必改。
- 测试：缺单测（正常路径与边界）是必改级问题；覆盖需对应设计矩阵。
- 文档：IMPLEMENTATION 所述改动/偏差/测试结果与代码逐项一致；VDERIFY/设计快照不能停留在返工前。
- 结构/排版：标题集合照模板；单 bullet 一事实；单元格 ≤ 两行。
