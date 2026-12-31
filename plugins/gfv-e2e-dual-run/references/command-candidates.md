# GFV 端到端双跑说明（gfv-e2e-dual-run 插件）

> 端到端双跑依赖具体集群（原生 Flink / GFV）、提交方式与固定用例，AIDevFlow 不内置其他项目的脚本；项目需提供 `scripts/gfv_e2e.sh`（或 `scripts/gfv-e2e.sh`）实现执行器，插件脚本 `scripts/e2e.sh` 检查 `e2e/sql/*.sql` 并委托执行。

## 项目执行脚本契约（scripts/gfv_e2e.sh）

1. 遍历 `e2e/sql/*.sql`（每条用例一个 SQL；固定文件系统输入放 `e2e/data/<intent>/`；print sink）。
2. 在原生 Flink 与 GFV 栈各运行一遍；仅作业状态到 FINISHED 视为成功（不接受超时/取消当通过）。
3. 将两端输出按 changelog（+I/-U/+U/-D）折叠回最终结果集后做精确对比（零容差：不多行、不少行、字段一致）。
4. 输出 `e2e/out/<intent>.native.out`、`e2e/out/<intent>.gfv.out`、`e2e/verify/<intent>.diff.txt` 与汇总 `e2e/verify/RESULTS.md`。
5. 全部用例 MATCH 返回 0，任一失败/不一致返回非 0。

## 证据树

```text
e2e/
  sql/      NNN_<intent>.sql
  data/     NNN_<intent>/*.csv
  out/      NNN_<intent>.native.out / .gfv.out + 提交日志
  verify/   NNN_<intent>.diff.txt + RESULTS.md
```

## 备注

- 若项目暂无 `scripts/gfv_e2e.sh`，AI 可在 configure-project 阶段按项目实际集群提交方式（flink/sql-client/脚本）起草候选，经用户确认后写入；插件不假设特定外部工具路径。
- 缺少 `e2e/sql/*.sql` 时 `e2e.sh` 报错；doctor 将其显示为 PENDING（verify 前需按 SPEC 创建固定输入与 SQL）。
