#!/usr/bin/env bash
# GFV format capability script (skill plugin: gfv-build-unit-test).
# Priority: project scripts/gfv_format.sh|gfv-format.sh -> direct per-repo checks.
# Usage: format.sh [check|fix [repo-path...]] (default: check repos/velox, repos/velox4j, repos/gluten)
set -euo pipefail
ROOT="${AIWF_PROJECT_ROOT:-$PWD}"
cd "$ROOT"

for cand in scripts/gfv_format.sh scripts/gfv-format.sh; do
  if [ -f "$cand" ]; then exec bash "$cand" "$@"; fi
done

mode="check"
if [ $# -ge 1 ]; then
  case "$1" in
    check|fix) mode="$1"; shift ;;
    *) echo "usage: $0 [check|fix [repo-path...]]" >&2; exit 2 ;;
  esac
fi
if [ $# -gt 0 ]; then
  repos=("$@")
else
  repos=()
  for r in repos/velox repos/velox4j repos/gluten; do [ -d "$r" ] && repos+=("$r"); done
fi
if [ ${#repos[@]} -eq 0 ]; then
  echo "ERROR: 未找到 repos/{velox,velox4j,gluten}，且项目无 scripts/gfv_format.sh。" >&2
  exit 1
fi

status=0

format_cpp_repo() { # <repo>
  local repo="$1" files f
  command -v clang-format >/dev/null 2>&1 || { echo "ERROR: clang-format 未安装，无法检查 $repo 的 C/C++ 格式" >&2; return 1; }
  mapfile -t files < <(
    { git -C "$repo" diff --name-only --diff-filter=ACMR HEAD -- '*.c' '*.cc' '*.cpp' '*.h' '*.hpp' 2>/dev/null || true
      git -C "$repo" ls-files --others --exclude-standard -- '*.c' '*.cc' '*.cpp' '*.h' '*.hpp' 2>/dev/null || true
    } | sort -u
  )
  for f in "${files[@]}"; do
    [ -f "$repo/$f" ] || continue
    if [ "$mode" = fix ]; then
      clang-format -i "$repo/$f" || return 1
    else
      clang-format --dry-run --Werror "$repo/$f" || return 1
    fi
  done
  return 0
}

for repo in "${repos[@]}"; do
  [ -d "$repo" ] || { echo "ERROR: repo not found: $repo" >&2; status=1; continue; }
  name="$(basename "$repo")"
  echo "== format($mode) $repo" >&2
  if [ -f "$repo/pom.xml" ] && [ "$name" = "velox4j" ]; then
    if [ "$mode" = fix ]; then (cd "$repo" && mvn -q spotless:apply) || status=1
    else (cd "$repo" && mvn -q spotless:check) || status=1; fi
  elif [ -f "$repo/gluten-flink/pom.xml" ] || [ "$name" = "gluten" ]; then
    format_cpp_repo "$repo" || status=1
    if [ -d "$repo/gluten-flink" ]; then
      if [ "$mode" = fix ]; then (cd "$repo/gluten-flink" && mvn -q spotless:apply -pl planner,ut) || status=1
      else (cd "$repo/gluten-flink" && mvn -q spotless:check -pl planner,ut) || status=1; fi
    fi
  else
    format_cpp_repo "$repo" || status=1
  fi
done
exit "$status"
