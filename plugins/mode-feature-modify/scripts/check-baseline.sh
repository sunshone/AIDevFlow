#!/usr/bin/env bash
# Machine check: feature-modify must have BASELINE.md and IMPACT_ANALYSIS.md populated.
set -euo pipefail
task="${AIWF_TASK:?AIWF_TASK not set}"
python3 - "$task" <<'PY'
import re
import sys
from pathlib import Path

task = Path(sys.argv[1])
fail = []
for name in ("BASELINE.md", "IMPACT_ANALYSIS.md"):
    p = task / name
    if not p.is_file():
        fail.append("missing %s" % name)
    elif p.stat().st_size < 120:
        fail.append("%s is too short/unfilled" % name)

def substantive_lines(text):
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(">") or line.startswith("```"):
            continue
        if re.match(r"^\|?[\s:|-]+\|?$", line):
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not any(cells):
                continue
        if re.match(r"^[-*]\s*[^:：]+[:：]\s*$", line):
            continue
        out.append(line)
    return out

def empty_labeled_bullets(text):
    return [m.group(1).strip() for m in re.finditer(r"^[-*]\s*([^:：\n]+)[:：]\s*$", text, re.M)]

baseline_p = task / "BASELINE.md"
if baseline_p.is_file():
    text = baseline_p.read_text(encoding="utf-8", errors="ignore")
    origin = re.search(r"origin_task\s*/\s*PR\s*[：:]\s*(.+)", text)
    commit = re.search(r"基线\s*commit[^\n：:]*[：:]\s*(.+)", text)
    pr_state = re.search(r"pr_state\s*[：:]\s*(.+)", text)
    if not origin or not origin.group(1).strip() or "<" in origin.group(1):
        fail.append("BASELINE.md origin_task/PR not filled")
    if not commit or not re.search(r"\b[0-9a-fA-F]{7,40}\b", commit.group(1)):
        fail.append("BASELINE.md baseline commit not filled (need full/abbrev SHA)")
    if not pr_state or pr_state.group(1).strip().strip("`") not in ("not_pushed", "in_review", "merged"):
        fail.append("BASELINE.md pr_state not filled/valid")
    empty = empty_labeled_bullets(text)
    if empty:
        fail.append("BASELINE.md has unfilled fields: %s" % ", ".join(empty[:4]))
    if not substantive_lines(text):
        fail.append("BASELINE.md has no filled content")

impact_p = task / "IMPACT_ANALYSIS.md"
if impact_p.is_file():
    text = impact_p.read_text(encoding="utf-8", errors="ignore")
    if re.search(r"<(?:task-name|按项目填写|待填写|\.\.\.)>", text):
        fail.append("IMPACT_ANALYSIS.md still contains template placeholders")
    empty = empty_labeled_bullets(text)
    if empty:
        fail.append("IMPACT_ANALYSIS.md has unfilled fields: %s" % ", ".join(empty[:4]))
    if not substantive_lines(text):
        fail.append("IMPACT_ANALYSIS.md has no filled content")

if fail:
    for m in fail:
        print(m)
    print("FAIL: baseline artifacts incomplete")
    sys.exit(1)
print("PASS: baseline artifacts present")
PY
