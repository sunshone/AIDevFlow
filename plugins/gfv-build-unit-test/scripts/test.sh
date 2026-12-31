#!/usr/bin/env bash
# GFV unit-test capability script (skill plugin: gfv-build-unit-test).
# Priority: project scripts/gfv_test.sh|gfv-test.sh -> direct tests:
#   optional C++ target via AIWF_VELOX_TEST_TARGET / $1 (ctest in AIWF_VELOX_BUILD_DIR or repos/velox/build)
#   velox4j: mvn test; gluten-flink: mvn test -pl ut -am
set -euo pipefail
ROOT="${AIWF_PROJECT_ROOT:-$PWD}"
cd "$ROOT"

for cand in scripts/gfv_test.sh scripts/gfv-test.sh; do
  if [ -f "$cand" ]; then exec bash "$cand" "$@"; fi
done

if [ $# -ge 1 ] && [ -n "${1:-}" ]; then
  export AIWF_VELOX_TEST_TARGET="${AIWF_VELOX_TEST_TARGET:-$1}"
  if [ $# -ge 2 ] && [ -n "${2:-}" ]; then export AIWF_VELOX_TEST_FILTER="${AIWF_VELOX_TEST_FILTER:-$2}"; fi
fi

status=0
ran=0
logdir="$ROOT/tmp/aiwf-plugin-tests"
mkdir -p "$logdir"

if [ -n "${AIWF_VELOX_TEST_TARGET:-}" ]; then
  ran=1
  builddir="${AIWF_VELOX_BUILD_DIR:-$ROOT/repos/velox/build}"
  if [ ! -d "$builddir" ] || ! command -v ctest >/dev/null 2>&1; then
    echo "ERROR: 已指定 C++ 单测目标 '${AIWF_VELOX_TEST_TARGET}'，但未找到 ctest 或构建目录 '$builddir'。" >&2
    echo "  请先构建 C++ 测试（或设置 AIWF_VELOX_BUILD_DIR），或提供项目 scripts/gfv_test.sh。" >&2
    status=1
  else
    echo "== velox C++ test: $AIWF_VELOX_TEST_TARGET (dir=$builddir)" >&2
    ctest_log="$logdir/velox-ctest.log"
    set +e
    if [ -n "${AIWF_VELOX_TEST_FILTER:-}" ]; then
      ctest --test-dir "$builddir" -R "$AIWF_VELOX_TEST_TARGET" --output-on-failure -C "${AIWF_VELOX_CTEST_CONFIG:-}" > "$ctest_log" 2>&1
    else
      ctest --test-dir "$builddir" -R "$AIWF_VELOX_TEST_TARGET" --output-on-failure > "$ctest_log" 2>&1
    fi
    rc=$?
    set -e
    cat "$ctest_log" >&2
    if [ "$rc" -ne 0 ]; then status=1; fi
  fi
elif [ -d repos/velox ]; then
  echo "WARN: 未指定 AIWF_VELOX_TEST_TARGET/位置参数，C++ 单测未执行；需要时请设置目标并在 repos/velox/build 或 AIWF_VELOX_BUILD_DIR 有 ctest" >&2
fi

if [ -d repos/velox4j ]; then
  ran=1
  echo "== velox4j: mvn -q test" >&2
  log="$logdir/velox4j-test.log"
  set +e
  (cd repos/velox4j && mvn -q test) > "$log" 2>&1
  rc=$?
  set -e
  cat "$log" >&2
  if [ "$rc" -ne 0 ]; then status=1; fi
fi

if [ -d repos/gluten/gluten-flink ]; then
  ran=1
  echo "== gluten-flink: mvn -q test -pl ut -am" >&2
  log="$logdir/gluten-flink-test.log"
  set +e
  (cd repos/gluten/gluten-flink && mvn -q test -pl ut -am) > "$log" 2>&1
  rc=$?
  set -e
  cat "$log" >&2
  if [ "$rc" -ne 0 ]; then status=1; fi
fi

if [ "$ran" = 0 ]; then
  echo "ERROR: 未发现可执行的 GFV 单测入口（repos/velox4j、repos/gluten/gluten-flink 或 AIWF_VELOX_TEST_TARGET），且项目无 scripts/gfv_test.sh。" >&2
  exit 1
fi
exit "$status"
