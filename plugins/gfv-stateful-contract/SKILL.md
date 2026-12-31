---
name: gfv-stateful-contract
description: GFV 有状态算子实现契约对照：后端保证、typed 状态句柄选型、生命周期范式（建后端五步/addInput-advance 七步）与陷阱清单
---

# GFV 有状态算子实现契约

## 使用方式

1. 先定位项目/团队提供的实现契约文档（如 `knowledge/contracts/` 或项目 `docs/` 下的契约）；核对文档标注的接口基线日期/上游版本与本地仓库提交是否一致。
2. SPEC：记录契约版本、keyed/operator 状态属性与 Flink 原生源码依据；可行性对照契约逐项核对。
3. DESIGN：写状态选型表（句柄类型、key 形态、TTL/timer/watermark）、生命周期范式落位（initializeStateBackend / addInput / advance / checkpoint / close）、受影响三仓文件、单测矩阵与风险陷阱。
4. REVIEW/VERIFY：逐项核对契约检查清单；框架核心改动或框架能力不足必须进待裁决项。

## 参考

- `references/contract-pointer.md`：契约来源、版本核对与搬运注意。
- `checklists/contract.md`：design/verify 必查项。
