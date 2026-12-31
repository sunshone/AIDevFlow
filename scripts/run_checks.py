#!/usr/bin/env python3
"""Run plugin checks for a stage and write results under tasks/<task>/plugins/."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


VALID_STAGES = ["intake", "spec", "design", "implement", "verify", "retro"]


def main():
    ap = argparse.ArgumentParser(usage="%(prog)s [--task TASK] [--stage STAGE] | %(prog)s TASK STAGE")
    ap.add_argument("task", nargs="?", help="task directory (positional form)")
    ap.add_argument("stage", nargs="?", choices=VALID_STAGES, help="stage (positional form)")
    ap.add_argument("--task", dest="task_opt", default=None)
    ap.add_argument("--stage", dest="stage_opt", default=None, choices=VALID_STAGES)
    args = ap.parse_args()
    task = args.task_opt or args.task
    stage = args.stage_opt or args.stage
    if not task or not stage:
        ap.error("task and stage are required (use --task/--stage or positional TASK STAGE)")
    args.task = task
    args.stage = stage
    task_dir = Path(args.task).resolve()
    lock_file = task_dir / "plugins.lock.json"
    if not lock_file.is_file():
        print("ERROR: plugins.lock.json not found; run resolve_plugins.py first", file=sys.stderr)
        return 2
    lock = json.loads(lock_file.read_text(encoding="utf-8"))
    checks = lock.get("checks_by_stage", {}).get(args.stage, [])
    project_root = Path(os.environ.get("AIWF_PROJECT_ROOT", str(task_dir.parent.parent))).resolve()
    rows = []
    failed = False
    for c in checks:
        plugin = c["plugin"]
        cid = c["id"]
        out_dir = task_dir / "plugins" / plugin
        out_dir.mkdir(parents=True, exist_ok=True)
        if c["type"] == "checklist":
            status = "PENDING (reviewer)"
            detail = "Reviewer must confirm checklist: %s" % c["file"]
            rows.append((plugin, cid, c["severity"], status, c["file"]))
            (out_dir / ("%s-%s.md" % (args.stage, cid))).write_text(
                "# %s / %s\n\n- stage: %s\n- severity: %s\n- status: %s\n- checklist: `%s`\n\n> Checklist items must be confirmed by reviewer; record conclusion in review report.\n" % (
                    plugin, cid, args.stage, c["severity"], status, c["file"]), encoding="utf-8")
            continue
        f = Path(c["file"])
        if not f.is_file():
            status = "FAIL (missing file)"
            detail = str(f)
            failed = failed or c["severity"] == "blocker"
            rows.append((plugin, cid, c["severity"], status, str(f)))
        else:
            env = dict(os.environ, AIWF_TASK=str(task_dir), AIWF_PROJECT_ROOT=str(project_root), AIWF_STAGE=args.stage)
            cmd = ["bash", str(f)] if f.suffix == ".sh" else [sys.executable, str(f)]
            proc = subprocess.run(cmd, cwd=str(project_root), env=env, text=True, capture_output=True)
            status = "PASS" if proc.returncode == 0 else "FAIL (rc=%d)" % proc.returncode
            detail = (proc.stdout or "") + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")
            if proc.returncode != 0 and c["severity"] == "blocker":
                failed = True
            rows.append((plugin, cid, c["severity"], status, str(f)))
            (out_dir / ("%s-%s.md" % (args.stage, cid))).write_text(
                "# %s / %s\n\n- stage: %s\n- severity: %s\n- status: %s\n- file: `%s`\n- exit_code: %d\n\n```text\n%s\n```\n" % (
                    plugin, cid, args.stage, c["severity"], status, f, proc.returncode, detail.strip()), encoding="utf-8")
        print("%s %s/%s: %s" % (c["severity"], plugin, cid, status))
    summary = ["# CHECK_SUMMARY — %s — %s" % (lock.get("task", ""), args.stage), "",
               "| plugin | check | severity | status | file |", "|---|---|---|---|---|"]
    for r in rows:
        summary.append("| %s | %s | %s | %s | `%s` |" % r)
    if not rows:
        summary.append("")
        summary.append("该阶段无 active 插件检查项。")
    (task_dir / "plugins" / ("CHECK_SUMMARY-%s.md" % args.stage)).write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("summary: %s" % (task_dir / "plugins" / ("CHECK_SUMMARY-%s.md" % args.stage)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
