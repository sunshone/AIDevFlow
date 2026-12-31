#!/usr/bin/env bash
# Generate a stage brief listing core skill + active plugin skills/checks + expected artifacts.
# Usage: task-brief.sh <task-dir> <stage>
set -euo pipefail
if [ $# -ne 2 ]; then echo "usage: $0 <task-dir> <stage>" >&2; exit 2; fi
TASK_DIR="$1"; STAGE="$2"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
python3 - "$TASK_DIR" "$STAGE" "$SCRIPT_DIR/.." <<'PY'
import json, sys
from pathlib import Path
task = Path(sys.argv[1]).resolve(); stage = sys.argv[2]; root = Path(sys.argv[3]).resolve()
lockf = task / "plugins.lock.json"
if not lockf.is_file():
    print("ERROR: plugins.lock.json missing; run resolve_plugins.py first", file=sys.stderr); sys.exit(2)
lock = json.loads(lockf.read_text(encoding="utf-8"))
core_skills = {
 "intake": ["using-ai-dev-flow"],
 "spec": ["spec-from-card", "research-operator-card"],
 "design": ["design-contract"],
 "implement": ["implement-tdd", "debug-systematic", "verify-before-done"],
 "verify": ["verify-dual-run", "verify-before-done"],
 "retro": ["finish-retro", "update-knowledge-card"],
}.get(stage, [])
lines = ["# Stage brief — %s — %s" % (lock.get("task",""), stage), ""]
lines += ["- mode: `%s`" % lock.get("mode",""), "- change_kind: `%s`" % (lock.get("change_kind") or "—"),
          "- operator: `%s`" % (lock.get("operator") or "—"), "- variant: `%s`" % (lock.get("variant") or "—"),
          "- pr_state: `%s`" % lock.get("pr_state",""),
          "- origin_task: `%s`" % (lock.get("origin_task") or "—"),
          "- execution_rhythm: `%s`" % (lock.get("execution_rhythm") or "auto_until_gates"),
          "- project: `%s`" % lock.get("project",""), ""]
lines.append("## Core skills")
for s in core_skills:
    p = root / "skills" / s / "SKILL.md"
    lines.append("- `%s`" % p)
lines.append("")
lines.append("## Active plugins for this stage")
active = [p for p in lock.get("plugins", []) if stage in p.get("stages", [])]
if not active:
    lines.append("- 无")
for p in active:
    lines.append("- `%s` v%s (%s): `%s`" % (p["id"], p["version"], p["kind"], p["skill"]))
lines.append("")
lines.append("## Checks")
checks = lock.get("checks_by_stage", {}).get(stage, [])
if not checks:
    lines.append("- 无")
for c in checks:
    lines.append("- [%s] `%s`/`%s` (%s): `%s`" % (c["severity"], c["plugin"], c["id"], c["type"], c["file"]))
lines.append("")
lines.append("## Required artifacts")
for a in lock.get("required_artifacts", []):
    lines.append("- `%s`" % a)
lines.append("")
lines.append("## Action gates")
gates = lock.get("action_gates", [])
if not gates:
    lines.append("- 无")
for g in gates:
    lines.append("- `%s` (%s): %s — %s" % (g["id"], g["plugin"], g["action"], g["confirm"]))
lines.append("")
lines.append("## Operator pack")
op = lock.get("operator_pack")
if op:
    lines.append("- `%s` status=`%s` path=`%s`" % (op.get("operator"), op.get("status"), op.get("path")))
else:
    lines.append("- 未指定")
brief_dir = task / "briefs"; brief_dir.mkdir(exist_ok=True)
out = brief_dir / ("%s.md" % stage)
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(str(out))
PY
