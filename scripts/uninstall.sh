#!/usr/bin/env bash
# Uninstall AIDevFlow from a target project (inverse of install.sh).
# Removes by default: .aiwf/ (workflow/project.md/knowledge/intake/plugins),
# core skills/agents copied by install, and the AIDevFlow marker block from
# AGENTS.md / CLAUDE.md. Keeps tasks/, tmp/, e2e/.
# Options:
#   --target <dir>      target project (default: current directory)
#   --harness <name>    claude|opencode|codex|generic|all (default: all)
#   --keep-data         keep .aiwf/project.md, .aiwf/knowledge, .aiwf/intake (only remove .aiwf/workflow)
#   --purge             accepted for compatibility (default already removes .aiwf)
#   --dry-run           print actions without changing files
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="$PWD"; HARNESS="all"; PURGE=0; KEEP_DATA=0; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --target) [ $# -ge 2 ] || { echo "missing --target value" >&2; exit 2; }; TARGET="$2"; shift 2 ;;
    --harness) [ $# -ge 2 ] || { echo "missing --harness value" >&2; exit 2; }; HARNESS="$2"; shift 2 ;;
    --purge) PURGE=1; shift ;;
    --keep-data) KEEP_DATA=1; shift ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) echo "usage: $0 [--target <dir>] [--harness claude|opencode|codex|generic|all] [--keep-data] [--purge] [--dry-run]"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done
case "$HARNESS" in claude|opencode|codex|generic|all) ;; *) echo "bad harness: $HARNESS" >&2; exit 2 ;; esac
[ -d "$TARGET" ] || { echo "target not found: $TARGET" >&2; exit 2; }
TGT="$(cd "$TARGET" && pwd)"
[ "$TGT" != "/" ] || { echo "refusing to operate on /" >&2; exit 2; }

act() {
  if [ "$DRY" = 1 ]; then echo "[dry-run] $*"; else eval "$@"; fi
}
note() { echo "  $*"; }

# collect core skill names from source + static fallback
CORE_SKILLS=()
if [ -d "$SRC/skills" ]; then
  for d in "$SRC"/skills/*/; do
    [ -d "$d" ] && CORE_SKILLS+=("$(basename "$d")")
  done
fi
for s in using-ai-dev-flow talk-to-aidev spec-from-card design-contract implement-tdd review-diff verify-dual-run debug-systematic verify-before-done finish-retro update-knowledge-card research-operator-card; do
  found=0
  for x in "${CORE_SKILLS[@]:-}"; do [ "$x" = "$s" ] && found=1; done
  [ "$found" = 0 ] && CORE_SKILLS+=("$s")
done

remove_skills_from() { # <base-skills-dir>
  local base="$1" s dst
  [ -d "$base" ] || return 0
  for s in "${CORE_SKILLS[@]}"; do
    dst="$base/$s"
    if [ -e "$dst" ] || [ -L "$dst" ]; then
      note "remove skill: $dst"
      act "rm -rf \"$dst\""
    fi
  done
}
prune_dir() { # <dir> remove if empty
  local d="$1"
  if [ -d "$d" ] && [ -z "$(ls -A "$d" 2>/dev/null)" ]; then
    note "remove empty dir: $d"
    act "rmdir \"$d\" 2>/dev/null || true"
  fi
}
remove_agents_dir() { # <agents-root>
  local d="$1/aidev-flow"
  if [ -e "$d" ] || [ -L "$d" ]; then
    note "remove agents: $d"
    act "rm -rf \"$d\""
  fi
}

remove_entry_block() { # <file>
  local f="$1"
  [ -f "$f" ] || return 0
  python3 - "$f" "$DRY" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1]); dry = sys.argv[2] == "1"
start, end = "<!-- aidevflow:start -->", "<!-- aidevflow:end -->"
text = p.read_text(encoding="utf-8")
if start not in text or end not in text:
    sys.exit(0)
pre = text.split(start)[0]
post = text.split(end, 1)[1]
new = (pre.rstrip() + "\n\n" if pre.strip() else "") + (post.lstrip("\n") if post.strip() else "")
new = new.strip() + ("\n" if new.strip() else "")
if dry:
    print("[dry-run] remove AIDevFlow block from %s" % p)
    sys.exit(0)
if new.strip():
    p.write_text(new, encoding="utf-8")
    print("  remove AIDevFlow block: %s (user content kept)" % p)
else:
    p.unlink()
    print("  remove AIDevFlow block and empty entry: %s" % p)
PY
}

if [ "$HARNESS" = "all" ] || [ "$HARNESS" = "claude" ]; then
  remove_skills_from "$TGT/.claude/skills"
  remove_agents_dir "$TGT/.claude/agents"
  prune_dir "$TGT/.claude/skills"; prune_dir "$TGT/.claude/agents"; prune_dir "$TGT/.claude"
  remove_entry_block "$TGT/CLAUDE.md"
fi
if [ "$HARNESS" = "all" ] || [ "$HARNESS" = "opencode" ]; then
  remove_skills_from "$TGT/.opencode/skills"
  remove_agents_dir "$TGT/.opencode/agents"
  prune_dir "$TGT/.opencode/skills"; prune_dir "$TGT/.opencode/agents"; prune_dir "$TGT/.opencode"
  remove_entry_block "$TGT/AGENTS.md"
fi
if [ "$HARNESS" = "all" ] || [ "$HARNESS" = "codex" ]; then
  remove_skills_from "$TGT/.agents/skills"
  prune_dir "$TGT/.agents/skills"; prune_dir "$TGT/.agents"
  remove_entry_block "$TGT/AGENTS.md"
fi
if [ "$HARNESS" = "all" ] || [ "$HARNESS" = "generic" ]; then
  remove_entry_block "$TGT/AGENTS.md"
fi

WF="$TGT/.aiwf/workflow"
if [ -e "$WF" ] || [ -L "$WF" ]; then
  note "remove workflow: $WF"
  act "rm -rf \"$WF\""
fi

if [ "$KEEP_DATA" = 1 ]; then
  [ -f "$TGT/.aiwf/project.md" ] && note "kept (--keep-data): $TGT/.aiwf/project.md"
  [ -d "$TGT/.aiwf/knowledge" ] && note "kept (--keep-data): $TGT/.aiwf/knowledge"
  [ -d "$TGT/.aiwf/intake" ] && note "kept (--keep-data): $TGT/.aiwf/intake"
else
  if [ -d "$TGT/.aiwf" ] || [ -L "$TGT/.aiwf" ]; then
    note "remove .aiwf directory (project.md/knowledge/intake/workflow/plugins): $TGT/.aiwf"
    act "rm -rf \"$TGT/.aiwf\""
  fi
fi
for d in tasks tmp e2e; do
  [ -d "$TGT/$d" ] && note "kept: $TGT/$d"
done
extra=""
[ "$KEEP_DATA" = 1 ] && extra="$extra, keep-data=1"
[ "$DRY" = 1 ] && extra="$extra, dry-run=1"
echo "AIDevFlow uninstalled from $TGT (harness=$HARNESS$extra)"
