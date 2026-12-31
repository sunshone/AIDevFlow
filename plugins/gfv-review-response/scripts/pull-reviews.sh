#!/usr/bin/env bash
# Minimal read-only helper: pull GitHub PR reviews, review comments and issue comments to a markdown archive.
# Usage: pull-reviews.sh <owner/repo> <pr> [outfile]
set -euo pipefail
repo="${1:?owner/repo required}"
pr="${2:?pr number required}"
task="${AIWF_TASK:-.}"
out="${3:-$task/upstream/review-response/archive/$(echo "$repo" | tr '/' '-')-pr${pr}-review-archive.md}"
mkdir -p "$(dirname "$out")"
api="https://api.github.com/repos/$repo/pulls/$pr"
tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT
{
  echo "# Review archive — $repo PR #$pr"
  echo
  echo "> Pulled at $(date '+%F %T') (read-only; requires curl)."
  echo
  for ep in reviews comments issues/comments; do
    echo "## $ep"
    echo
    curl -fsSL --retry 2 --max-time 30 -H "Accept: application/vnd.github+json" \
      ${GITHUB_TOKEN:+-H "Authorization: Bearer $GITHUB_TOKEN"} \
      "$api/$ep?per_page=100" 2>/dev/null | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception as e:
    print("_fetch failed_:", e)
    sys.exit(0)
if not isinstance(data, list):
    print("_unexpected response_")
    sys.exit(0)
for c in data:
    user = (c.get("user") or {}).get("login", "?")
    state = c.get("state", "")
    path = c.get("path", "")
    line = c.get("line") or c.get("original_line") or ""
    cid = c.get("id", "")
    body = (c.get("body") or "").strip().replace("\n", "\n  ")
    print("- **%s** %s %s:%s id=%s\n\n  %s\n" % (user, state, path, line, cid, body))
' || true
    echo
  done
} > "$tmp"
mv "$tmp" "$out"
echo "archive written: $out"
