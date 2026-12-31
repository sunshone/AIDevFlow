#!/usr/bin/env python3
"""Create an AIDevFlow task from a CONFIRMED intake selection.

Human confirmation is mandatory: pass --decisions pointing to the
INTAKE_DECISIONS.json produced by `intake_select.py confirm`.
"""
import argparse
import datetime
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import intake_select as sel  # noqa: E402


def copy_tpl(src_name, dst):
    src = ROOT / "templates" / src_name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copyfile(src, dst)


def main():
    ap = argparse.ArgumentParser(description="Create a new AIDevFlow task (requires confirmed intake decisions)")
    ap.add_argument("--name", required=True)
    ap.add_argument("--decisions", required=True, help="path to confirmed INTAKE_DECISIONS.json")
    ap.add_argument("--project", default=".aiwf/project.md")
    ap.add_argument("--tasks-root", default="tasks")
    ap.add_argument("--workflow-root", default=None)
    args = ap.parse_args()

    workflow_root = Path(args.workflow_root).resolve() if args.workflow_root else ROOT
    project = Path(args.project)
    if not project.is_file():
        print("ERROR: project config not found: %s" % project, file=sys.stderr)
        return 1
    dec_path = Path(args.decisions)
    if not dec_path.is_file():
        print("ERROR: decisions file not found: %s" % args.decisions, file=sys.stderr)
        return 1
    import json
    try:
        dec = json.loads(dec_path.read_text(encoding="utf-8"))
    except Exception as e:
        print("ERROR: invalid decisions JSON: %s" % e, file=sys.stderr)
        return 1
    if dec.get("status") != "confirmed" or not (dec.get("user_reply") or "").strip():
        print("ERROR: intake selection is not confirmed by a human; run intake_select.py confirm first", file=sys.stderr)
        return 2
    if dec.get("task") != args.name:
        print("ERROR: decisions task (%s) does not match --name (%s)" % (dec.get("task"), args.name), file=sys.stderr)
        return 2
    fields = dict(dec.get("selected", {}))
    fields["task"] = args.name
    exclude = fields.get("exclude_plugins", []) or []

    task_dir = Path(args.tasks_root) / args.name
    if task_dir.exists():
        print("ERROR: task directory already exists: %s" % task_dir, file=sys.stderr)
        return 1
    for sub in ("architect", "developer", "verifier", "reviewer", "plugins", "commits", "upstream", "briefs", "review"):
        (task_dir / sub).mkdir(parents=True, exist_ok=True)

    (task_dir / "PROMPT.md").write_text(sel.prompt_text(fields, exclude), encoding="utf-8")
    for tpl, dst in [
        ("TASK_STATE.md", task_dir / "TASK_STATE.md"),
        ("PROGRESS.md", task_dir / "PROGRESS.md"),
        ("USER_GATES.md", task_dir / "USER_GATES.md"),
        ("SPEC.md", task_dir / "architect/SPEC.md"),
        ("DESIGN.md", task_dir / "architect/DESIGN.md"),
        ("SUMMARY.md", task_dir / "architect/SUMMARY.md"),
        ("IMPLEMENTATION.md", task_dir / "developer/IMPLEMENTATION.md"),
        ("PR.md", task_dir / "developer/PR.md"),
        ("VERIFY.md", task_dir / "verifier/VERIFY.md"),
        ("BASELINE.md", task_dir / "BASELINE.md"),
        ("IMPACT_ANALYSIS.md", task_dir / "IMPACT_ANALYSIS.md"),
        ("REVIEW_TRIAGE.md", task_dir / "REVIEW_TRIAGE.md"),
        ("REMOVAL_CHECKLIST.md", task_dir / "REMOVAL_CHECKLIST.md"),
        ("RETROSPECTIVE.md", task_dir / "RETROSPECTIVE.md"),
    ]:
        copy_tpl(tpl, dst)
        text = dst.read_text(encoding="utf-8").replace("<task-name>", args.name)
        dst.write_text(text, encoding="utf-8")

    # copy audited intake decisions
    shutil.copyfile(dec_path, task_dir / "INTAKE_DECISIONS.json")
    dec_md = dec_path.with_suffix(".md")
    if dec_md.is_file():
        shutil.copyfile(dec_md, task_dir / "INTAKE_DECISIONS.md")
    else:
        (task_dir / "INTAKE_DECISIONS.md").write_text(
            sel.render_decisions_md(dec, dec.get("user_reply", "")), encoding="utf-8")

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with (task_dir / "PROGRESS.md").open("a", encoding="utf-8") as f:
        f.write("| %s | controller | 用户门禁0已确认，按选择单建立任务与模板 |\n" % now)
    # record user gate 0 in USER_GATES.md
    d = dec
    with (task_dir / "USER_GATES.md").open("a", encoding="utf-8") as f:
        f.write("\n### 用户门禁 0 — Intake Selection Gate（任务创建前，必填）\n\n")
        f.write("- 状态：已确认\n- 确认时间：%s\n- 用户原始答复：\n\n```text\n%s\n```\n\n" % (
            d.get("confirmed_at", now), d.get("user_reply", "")))
        f.write("- 最终选择：mode=%s%s；operator=%s；variant=%s；tags=%s；plugins=%s；取消可选插件=%s\n" % (
            fields.get("mode"), ("/" + fields.get("change_kind")) if fields.get("change_kind") else "",
            fields.get("operator") or "-", fields.get("variant") or "-",
            ",".join(fields.get("tags", [])) or "-",
            ",".join((d.get("plugins") or {}).get("active", [])) or "-",
            ",".join(exclude) or "-"))

    project_root = project.resolve().parent.parent if project.resolve().parent.name == ".aiwf" else project.resolve().parent
    (project_root / "tmp" / args.name / "logs" / "cmd-outputs").mkdir(parents=True, exist_ok=True)
    (project_root / "tmp" / args.name / "logs" / "jobs").mkdir(parents=True, exist_ok=True)

    cmd = [sys.executable, str(workflow_root / "scripts" / "resolve_plugins.py"),
           "--task", str(task_dir), "--project", str(project), "--workflow-root", str(workflow_root)]
    rc = subprocess.call(cmd)
    if rc != 0:
        return rc
    print("task created: %s" % task_dir)
    print("next: read tasks/%s/PLUGINS.md and TASK_STATE.md; start with stage intake/spec" % args.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
