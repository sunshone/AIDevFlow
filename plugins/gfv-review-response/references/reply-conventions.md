# 回复惯例（摘要）

回复骨架：开头 @reviewer + 感谢 + 一句话概括处理结果；随后逐条对应：

```text
@<reviewer> Thanks for the review! <一句概括>

- **<意见 1>**: <做了什么> — pushed in <sha8>.
- **<意见 2>**: <做了什么> — pushed in <sha8>.
- **<未采纳建议>**: noted, <原因>.
```

| 分类 | 回复要点 |
|---|---|
| must-fix | 复述问题、改动一句话、引用钉住修复的测试名与 commit |
| decision-needed | 呈现用户裁决与依据，注明文档/测试位置 |
| evidence-first | 结论先行 + 证据链（源码锚点→实证输出），末句说明是否改动及 commit |
| wording | reworded in <sha8>; comment-only change, no code change |
| suggestion | 采纳则同 must-fix；不采纳写原因 |

回复草稿落 `tasks/<task>/upstream/review-response/replies/<repo>-pr<N>-reply.md`，每轮刷新；默认一条总评回复，需代码上下文时另在行级评论处回复。全文逐条确认后才发布。
