#!/usr/bin/env bash
# Install AIDevFlow into a target project for a given harness.
# Usage: install.sh --target <dir> --harness claude|opencode|codex|generic [--link]
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
TARGET=""; HARNESS=""; LINK=0
while [ $# -gt 0 ]; do
  case "$1" in
    --target) [ $# -ge 2 ] || { echo "missing --target value" >&2; exit 2; }; TARGET="$2"; shift 2 ;;
    --harness) [ $# -ge 2 ] || { echo "missing --harness value" >&2; exit 2; }; HARNESS="$2"; shift 2 ;;
    --link) LINK=1; shift ;;
    -h|--help) echo "usage: $0 --target <dir> --harness claude|opencode|codex|generic [--link]"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done
[ -n "$TARGET" ] || { echo "--target required" >&2; exit 2; }
case "$HARNESS" in claude|opencode|codex|generic) ;; *) echo "bad harness: $HARNESS" >&2; exit 2 ;; esac
command -v python3 >/dev/null || { echo "python3 required" >&2; exit 2; }
mkdir -p "$TARGET"
TGT="$(cd "$TARGET" && pwd)"
mkdir -p "$TGT/.aiwf/knowledge/operators"
WF="$TGT/.aiwf/workflow"
rm -rf "$WF"
if [ "$LINK" = 1 ]; then
  ln -s "$SRC" "$WF"
else
  mkdir -p "$WF"
  cp -R "$SRC/." "$WF/"
  rm -rf "$WF/.git"
fi
[ -f "$TGT/.aiwf/project.md" ] || cp "$SRC/profile/project.template.md" "$TGT/.aiwf/project.md"
# Auto-fill project/harness/commands where possible; preserves existing custom values.
python3 "$WF/scripts/init_project.py" --target "$TGT" --harness "$HARNESS" --write

install_skills() {
  local dst="$1"
  mkdir -p "$dst"
  for d in "$SRC"/skills/*/; do
    [ -d "$d" ] || continue
    local name; name="$(basename "$d")"
    rm -rf "$dst/$name"
    cp -R "$d" "$dst/$name"
  done
}
install_agents() {
  local dst="$1"
  mkdir -p "$dst/aidev-flow"
  for f in "$SRC"/agents/*.md; do cp "$f" "$dst/aidev-flow/$(basename "$f")"; done
}

ENTRY_FILE=""
case "$HARNESS" in
  claude)
    install_skills "$TGT/.claude/skills"
    install_agents "$TGT/.claude/agents"
    ENTRY_FILE="$TGT/CLAUDE.md"
    ;;
  opencode)
    install_skills "$TGT/.opencode/skills"
    install_agents "$TGT/.opencode/agents"
    ENTRY_FILE="$TGT/AGENTS.md"
    ;;
  codex)
    install_skills "$TGT/.agents/skills"
    ENTRY_FILE="$TGT/AGENTS.md"
    ;;
  generic)
    ENTRY_FILE="$TGT/AGENTS.md"
    ;;
esac

python3 - "$ENTRY_FILE" "$HARNESS" <<'PY'
import sys
from pathlib import Path
entry = Path(sys.argv[1]); harness = sys.argv[2]
start, end = "<!-- aidevflow:start -->", "<!-- aidevflow:end -->"
block = f"""{start}
## AIDevFlow ({harness})

- 开工先读：`.aiwf/workflow/skills/using-ai-dev-flow/SKILL.md`
- 固定流程与门禁：`.aiwf/workflow/WORKFLOW.md`；插件接口：`.aiwf/workflow/PLUGIN_API.md`
- 项目配置：`.aiwf/project.md`；任务目录：`tasks/<task>/`
- 新建任务（用户门禁0）：先用 `intake_select.py prepare` 生成带 AI 默认项的选择单并呈报用户，用户确认后 `intake_select.py confirm`，再 `start_task.py --name <task> --decisions .aiwf/intake/<task>/INTAKE_DECISIONS.json`
- 阶段 brief：`bash .aiwf/workflow/scripts/task-brief.sh tasks/<task> <stage>`
- 插件检查：`bash .aiwf/workflow/scripts/run-checks.sh --task tasks/<task> --stage <stage>`
- 规则：先读 `TASK_STATE.md` 与 `PLUGINS.md`；按阶段加载 active 插件；门禁二值签字；外部动作先确认。
{end}"""
old = entry.read_text(encoding="utf-8") if entry.is_file() else ""
if start in old and end in old:
    pre = old.split(start)[0]
    post = old.split(end, 1)[1]
    new = pre + block + post
else:
    new = (old.rstrip() + "\n\n" if old.strip() else "") + block + "\n"
entry.write_text(new, encoding="utf-8")
PY

echo "AIDevFlow installed:"
echo "  workflow: $WF"
echo "  project config: $TGT/.aiwf/project.md"
echo "  entry: $ENTRY_FILE"
if [ "$HARNESS" = claude ]; then
  echo "  optional hook template: $WF/adapters/claude/hooks/session-start (see hooks.json.example)"
fi
echo "next: run 'python3 .aiwf/workflow/scripts/doctor.py --target \"$TGT\"' ; then open a new opencode/claude session and follow the README natural-language quick start"
