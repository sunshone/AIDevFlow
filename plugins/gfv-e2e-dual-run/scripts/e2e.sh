#!/usr/bin/env bash
# GFV e2e dual-run capability script (skill plugin: gfv-e2e-dual-run).
# The concrete dual-run execution is project/cluster-specific: it must be provided by
# project scripts/gfv_e2e.sh (or scripts/gfv-e2e.sh). This plugin script validates the
# evidence layout preconditions and delegates to that project runner.
# Expected contract of project runner: exit 0 only when every e2e/sql/*.sql case runs on both
# native Flink and GFV stack to FINISHED and folded changelog results match exactly; write
# diffs + e2e/verify/RESULTS.md under project e2e/.
set -euo pipefail
ROOT="${AIWF_PROJECT_ROOT:-$PWD}"
cd "$ROOT"

for cand in scripts/gfv_e2e.sh scripts/gfv-e2e.sh; do
  if [ -f "$cand" ]; then exec bash "$cand" "$@"; fi
done

mkdir -p e2e/sql e2e/data e2e/out e2e/verify
shopt -s nullglob
sqls=(e2e/sql/*.sql)
if [ ${#sqls[@]} -eq 0 ]; then
  echo "ERROR: e2e/sql/ 下没有用例 SQL；请按 SPEC 准备固定输入与 SQL 用例（一条用例一个 SQL）。" >&2
  exit 1
fi

echo "ERROR: 未配置端到端双跑执行脚本。请提供项目 scripts/gfv_e2e.sh（或 scripts/gfv-e2e.sh）：" >&2
echo "  要求：遍历 e2e/sql/*.sql，在原生产物与 GFV 产物上各运行一遍（print sink、固定输入、作业 FINISHED），" >&2
echo "        将 changelog 折叠回最终结果集做精确对比，输出 e2e/verify/*.diff.txt 与 e2e/verify/RESULTS.md；全部一致返回 0，否则非 0。" >&2
echo "  可由 AI 按 configure-project 检查集群/提交方式后起草该脚本，经你确认后写入项目 scripts/。" >&2
exit 1
