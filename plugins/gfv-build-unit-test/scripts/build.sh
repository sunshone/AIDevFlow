#!/usr/bin/env bash
# GFV build capability script (skill plugin: gfv-build-unit-test).
# Priority: project scripts/gfv_build.sh|gfv-build.sh -> default Maven build of velox4j/gluten-flink repos.
# No dependency on other projects/workflow repositories.
set -euo pipefail
ROOT="${AIWF_PROJECT_ROOT:-$PWD}"
cd "$ROOT"

for cand in scripts/gfv_build.sh scripts/gfv-build.sh; do
  if [ -f "$cand" ]; then exec bash "$cand" "$@"; fi
done

status=0
ran=0
if [ -d repos/velox4j ]; then
  ran=1
  echo "== build velox4j: mvn -q -DskipTests install" >&2
  (cd repos/velox4j && mvn -q -DskipTests install) || status=1
fi
if [ -d repos/gluten/gluten-flink ]; then
  ran=1
  echo "== build gluten-flink: mvn -q -DskipTests install" >&2
  (cd repos/gluten/gluten-flink && mvn -q -DskipTests install) || status=1
fi

if [ "$ran" = 0 ]; then
  echo "ERROR: 未找到 repos/velox4j 或 repos/gluten/gluten-flink，且项目无 scripts/gfv_build.sh。" >&2
  echo "  请在项目根准备 GFV 源码仓（repos/{velox,velox4j,gluten,flink}），或提供项目 scripts/gfv_build.sh 实现完整构建/部署。" >&2
  exit 1
fi
if [ "$status" != 0 ]; then
  echo "ERROR: GFV 默认 Maven 构建失败。" >&2
  exit "$status"
fi
echo "NOTE: 已执行默认 Maven 构建；如需 C++ 原生构建、jar 部署到 Flink 等完整流程，请提供项目 scripts/gfv_build.sh 覆盖。" >&2
exit 0
