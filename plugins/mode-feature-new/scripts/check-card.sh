#!/usr/bin/env bash
# Machine check for mode-feature-new: operator card must be verified before spec/design gates.
set -euo pipefail
task="${AIWF_TASK:?AIWF_TASK not set}"
python3 - "$task" <<'PY'
import json, sys
from pathlib import Path

task = Path(sys.argv[1])
lock_file = task / "plugins.lock.json"
if not lock_file.is_file():
    print("FAIL: plugins.lock.json missing in %s" % task)
    sys.exit(1)
lock = json.loads(lock_file.read_text(encoding="utf-8"))
op = lock.get("operator") or ""
pack = lock.get("operator_pack") or {}
if not op:
    print("PASS: operator not specified; card-verified check skipped")
    sys.exit(0)
status = pack.get("status")
path = pack.get("path")
if status != "verified":
    print("FAIL: operator card '%s' status=%s; run research-operator-card and mark verified before design (path=%s)" % (op, status, path))
    sys.exit(1)
if not path or not Path(path).is_file():
    print("FAIL: operator card file missing for '%s': %s" % (op, path))
    sys.exit(1)
print("PASS: operator card '%s' verified (%s)" % (op, path))
PY
