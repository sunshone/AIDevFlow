#!/usr/bin/env bash
# Generate a review package: commit list + stat + full diff with context.
# Usage: review-package.sh <task-dir> <base> <head>
set -euo pipefail
if [ $# -ne 3 ]; then echo "usage: $0 <task-dir> <base> <head>" >&2; exit 2; fi
TASK_DIR="$(cd "$1" && pwd)"; BASE="$2"; HEAD="$3"
ROOT="$(cd "$TASK_DIR/../.." && pwd)"
git -C "$ROOT" rev-parse --verify --quiet "${BASE}^{commit}" >/dev/null || { echo "bad base: $BASE" >&2; exit 2; }
git -C "$ROOT" rev-parse --verify --quiet "${HEAD}^{commit}" >/dev/null || { echo "bad head: $HEAD" >&2; exit 2; }
git -C "$ROOT" merge-base --is-ancestor "$BASE" "$HEAD" || { echo "base is not ancestor of head" >&2; exit 3; }
[ "$(git -C "$ROOT" rev-list --count "$BASE..$HEAD")" -gt 0 ] || { echo "empty commit range" >&2; exit 3; }
b7="$(git -C "$ROOT" rev-parse --short "$BASE")"; h7="$(git -C "$ROOT" rev-parse --short "$HEAD")"
mkdir -p "$TASK_DIR/review"
OUT="$TASK_DIR/review/${b7}..${h7}.diff"
{
  echo "# Review package: $BASE..$HEAD"
  echo
  echo "## Commits"
  git -C "$ROOT" log --oneline "$BASE..$HEAD"
  echo
  echo "## Stat"
  git -C "$ROOT" diff --stat "$BASE..$HEAD"
  echo
  echo "## Diff"
  git -C "$ROOT" diff -U10 "$BASE..$HEAD"
} > "$OUT"
echo "$OUT"
