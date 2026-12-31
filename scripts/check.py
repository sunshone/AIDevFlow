#!/usr/bin/env python3
"""AIDevFlow L1 checks: core, plugins, skills, cards, artifacts, activation."""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VALID_STAGES = ["intake", "spec", "design", "implement", "verify", "retro"]
VALID_KINDS = {"constraint", "check", "capability", "knowledge", "style", "operator"}
VALID_MODES = {"feature-new", "feature-modify"}
BANNED = re.compile(r"(?i)\b(gfv|gluten|velox4j?|windowrank|window-rank|rank)\b")

CORE_FILES = [
    "WORKFLOW.md", "PLUGIN_API.md",
    "agents/controller.md", "agents/architect.md", "agents/developer.md",
    "agents/verifier.md", "agents/reviewer.md",
    "profile/preferences.md", "profile/project.template.md",
]
REQUIRED_TEMPLATES = [
    "PROMPT.md", "TASK_STATE.md", "PROGRESS.md", "USER_GATES.md", "SPEC.md",
    "DESIGN.md", "IMPLEMENTATION.md", "VERIFY.md", "REVIEW.md", "PR.md",
    "SUMMARY.md", "operator-card.md", "BASELINE.md", "IMPACT_ANALYSIS.md",
    "REVIEW_TRIAGE.md", "REMOVAL_CHECKLIST.md", "INTAKE_DECISIONS.md",
    "RETROSPECTIVE.md",
]
CARD_META = ["id", "family", "variants", "operator_kind", "status", "verified_at", "source_commit", "reviewed_by"]
CARD_SECTIONS = ["## 身份与范围", "## 来源锚点", "## 语义与 changelog", "## 参数", "## 状态模型",
                 "## 平台映射与契约", "## 验证矩阵", "## 陷阱与范围外", "## 开放问题"]

errors = []


def err(msg):
    errors.append(msg)
    print("FAIL: %s" % msg)


def parse_frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not m:
        return {}
    data = {}
    for raw in m.group(1).splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if v.startswith("[") and v.endswith("]"):
            data[k] = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
        else:
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            elif " #" in v:
                v = v.split(" #", 1)[0].strip()
            data[k] = v
    return data


def check_core():
    for rel in CORE_FILES:
        p = ROOT / rel
        if not p.is_file():
            err("core file missing: %s" % rel)
        elif BANNED.search(p.read_text(encoding="utf-8")):
            err("core file contains domain term: %s" % rel)
    for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
        if BANNED.search(p.read_text(encoding="utf-8")):
            err("core skill contains domain term: %s" % p.relative_to(ROOT))
    for p in sorted((ROOT / "templates").glob("*.md")):
        if BANNED.search(p.read_text(encoding="utf-8")):
            err("core template contains domain term: %s" % p.relative_to(ROOT))
    if not errors:
        print("PASS: core domain-free and complete")


def check_plugins():
    plugins_dir = ROOT / "plugins"
    manifests = {}
    for pdir in sorted(plugins_dir.iterdir()):
        if not pdir.is_dir():
            continue
        mf = pdir / "plugin.json"
        if not mf.is_file():
            err("plugin missing plugin.json: %s" % pdir.name)
            continue
        try:
            m = json.loads(mf.read_text(encoding="utf-8"))
        except Exception as e:
            err("invalid JSON in %s: %s" % (mf.relative_to(ROOT), e))
            continue
        for key in ("id", "name", "version", "core", "kind", "stages", "when", "skill"):
            if key not in m:
                err("plugin %s missing field %s" % (pdir.name, key))
        if m.get("id") != pdir.name:
            err("plugin id mismatch dir: %s vs %s" % (m.get("id"), pdir.name))
        if m.get("kind") not in VALID_KINDS:
            err("plugin %s invalid kind %s" % (pdir.name, m.get("kind")))
        for st in m.get("stages", []):
            if st not in VALID_STAGES:
                err("plugin %s invalid stage %s" % (pdir.name, st))
        if not isinstance(m.get("when"), dict):
            err("plugin %s when must be object" % pdir.name)
        if "optional" in m and not isinstance(m.get("optional"), bool):
            err("plugin %s optional must be boolean" % pdir.name)
        if not (pdir / str(m.get("skill", ""))).is_file():
            err("plugin %s skill missing" % pdir.name)
        for ref in m.get("references", []) or []:
            if not (pdir / ref).is_file():
                err("plugin %s reference missing: %s" % (pdir.name, ref))
        for sc in m.get("scripts", []) or []:
            if not (pdir / sc).is_file():
                err("plugin %s script missing: %s" % (pdir.name, sc))
        for chk in m.get("checks", []) or []:
            if chk.get("type") not in ("script", "checklist"):
                err("plugin %s check %s invalid type" % (pdir.name, chk.get("id")))
            if chk.get("severity") not in ("blocker", "warn"):
                err("plugin %s check %s invalid severity" % (pdir.name, chk.get("id")))
            if not (pdir / str(chk.get("file", ""))).is_file():
                err("plugin %s check file missing: %s" % (pdir.name, chk.get("file")))
            for st in chk.get("stages", []) or []:
                if st not in VALID_STAGES:
                    err("plugin %s check %s invalid stage %s" % (pdir.name, chk.get("id"), st))
        for gate in m.get("action_gates", []) or []:
            for key in ("id", "action", "confirm"):
                if key not in gate:
                    err("plugin %s action_gate missing %s" % (pdir.name, key))
        manifests[m.get("id")] = m
    for pid, m in manifests.items():
        for req in m.get("requires", []) or []:
            if req not in manifests:
                err("plugin %s requires missing plugin %s" % (pid, req))
        for c in m.get("conflicts", []) or []:
            if c not in manifests:
                err("plugin %s conflicts unknown plugin %s" % (pid, c))
    if not errors:
        print("PASS: %d plugin manifests valid" % len(manifests))


def check_skills():
    paths = list((ROOT / "skills").glob("*/SKILL.md")) + list((ROOT / "plugins").glob("*/SKILL.md"))
    for p in sorted(paths):
        text = p.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if not fm.get("name") or not fm.get("description"):
            err("skill missing name/description: %s" % p.relative_to(ROOT))
        if len(text.encode("utf-8")) >= 12000:
            err("skill >= 12KB: %s" % p.relative_to(ROOT))
    if not errors:
        print("PASS: %d skill files valid" % len(paths))


def check_cards():
    cards = sorted((ROOT / "knowledge" / "operators").glob("*/card.md"))
    for p in cards:
        text = p.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        for key in CARD_META:
            if key not in fm:
                err("card %s missing metadata %s" % (p.relative_to(ROOT), key))
        st = fm.get("status", "")
        if st not in ("draft", "verified", "stale"):
            err("card %s invalid status %s" % (p.relative_to(ROOT), st))
        if st == "verified" and not fm.get("verified_at"):
            err("card %s verified without verified_at" % p.relative_to(ROOT))
        for sec in CARD_SECTIONS:
            if sec not in text:
                err("card %s missing section %s" % (p.relative_to(ROOT), sec))
    if not errors:
        print("PASS: %d operator cards valid" % len(cards))


def check_artifacts():
    for name in REQUIRED_TEMPLATES:
        p = ROOT / "templates" / name
        if not p.is_file():
            err("template missing: %s" % name)
        elif len(p.read_text(encoding="utf-8").strip()) < 20:
            err("template too short: %s" % name)
        elif not (p.read_text(encoding="utf-8").lstrip().startswith("#") or p.read_text(encoding="utf-8").startswith("---")):
            err("template missing heading: %s" % name)
    if not errors:
        print("PASS: %d templates valid" % len(REQUIRED_TEMPLATES))


STAGE_CORE_ARTIFACTS = {
    "intake": ["INTAKE_DECISIONS.md", "INTAKE_DECISIONS.json", "PROMPT.md", "PLUGINS.md",
               "plugins.lock.json", "TASK_STATE.md", "PROGRESS.md", "USER_GATES.md"],
    "spec": ["architect/SPEC.md", "reviewer/SPEC_REVIEW.md"],
    "design": ["architect/DESIGN.md", "reviewer/DESIGN_REVIEW.md"],
    "implement": ["developer/IMPLEMENTATION.md", "reviewer/CODE_REVIEW.md"],
    "verify": ["verifier/VERIFY.md", "reviewer/RESULT_REVIEW.md"],
    "retro": ["developer/PR.md", "architect/SUMMARY.md", "RETROSPECTIVE.md"],
}
MODE_ARTIFACTS = {"BASELINE.md", "IMPACT_ANALYSIS.md", "REVIEW_TRIAGE.md", "REMOVAL_CHECKLIST.md"}
ARTIFACT_PATHS = {
    "PROMPT.md": "PROMPT.md",
    "PLUGINS.md": "PLUGINS.md",
    "TASK_STATE.md": "TASK_STATE.md",
    "PROGRESS.md": "PROGRESS.md",
    "USER_GATES.md": "USER_GATES.md",
    "INTAKE_DECISIONS.md": "INTAKE_DECISIONS.md",
    "SPEC.md": "architect/SPEC.md",
    "DESIGN.md": "architect/DESIGN.md",
    "SUMMARY.md": "architect/SUMMARY.md",
    "IMPLEMENTATION.md": "developer/IMPLEMENTATION.md",
    "PR.md": "developer/PR.md",
    "VERIFY.md": "verifier/VERIFY.md",
    "BASELINE.md": "BASELINE.md",
    "IMPACT_ANALYSIS.md": "IMPACT_ANALYSIS.md",
    "REVIEW_TRIAGE.md": "REVIEW_TRIAGE.md",
    "REMOVAL_CHECKLIST.md": "REMOVAL_CHECKLIST.md",
    "RETROSPECTIVE.md": "RETROSPECTIVE.md",
}
REVIEW_REPORT_NAMES = {"SPEC_REVIEW.md", "DESIGN_REVIEW.md", "CODE_REVIEW.md", "RESULT_REVIEW.md"}
ARTIFACT_TEMPLATE = {
    "PROMPT.md": "PROMPT.md",
    "TASK_STATE.md": "TASK_STATE.md",
    "PROGRESS.md": "PROGRESS.md",
    "USER_GATES.md": "USER_GATES.md",
    "INTAKE_DECISIONS.md": "INTAKE_DECISIONS.md",
    "SPEC.md": "SPEC.md",
    "DESIGN.md": "DESIGN.md",
    "IMPLEMENTATION.md": "IMPLEMENTATION.md",
    "VERIFY.md": "VERIFY.md",
    "PR.md": "PR.md",
    "SUMMARY.md": "SUMMARY.md",
    "BASELINE.md": "BASELINE.md",
    "IMPACT_ANALYSIS.md": "IMPACT_ANALYSIS.md",
    "REVIEW_TRIAGE.md": "REVIEW_TRIAGE.md",
    "REMOVAL_CHECKLIST.md": "REMOVAL_CHECKLIST.md",
    "RETROSPECTIVE.md": "RETROSPECTIVE.md",
}


def heading_sets(text):
    h1, h2 = [], []
    for line in text.splitlines():
        m = re.match(r"^(#{1,2})\s+(.+?)\s*$", line)
        if not m:
            continue
        title = m.group(2).strip()
        if len(m.group(1)) == 1:
            h1.append(title)
        else:
            h2.append(title)
    return h1, h2


def check_task_artifacts(task_arg, stage):
    task_dir = Path(task_arg).resolve()
    before = len(errors)
    lock_file = task_dir / "plugins.lock.json"
    if not task_dir.is_dir():
        err("task directory not found: %s" % task_dir)
        return
    lock = {}
    if lock_file.is_file():
        try:
            lock = json.loads(lock_file.read_text(encoding="utf-8"))
        except Exception as e:
            err("invalid plugins.lock.json: %s" % e)
    required = list(STAGE_CORE_ARTIFACTS.get(stage, []))
    if stage != "intake":
        for a in lock.get("required_artifacts", []) or []:
            if a in MODE_ARTIFACTS and a not in required:
                required.append(a)
    if stage == "retro":
        for a in lock.get("required_artifacts", []) or []:
            if a == "REVIEW.md":
                continue
            rel = ARTIFACT_PATHS.get(a, a)
            if rel not in required:
                required.append(rel)
    for rel in required:
        p = task_dir / rel
        if not p.is_file():
            err("task artifact missing (%s/%s): %s" % (stage, task_dir.name, rel))
            continue
        text = p.read_text(encoding="utf-8")
        if len(text.strip()) < 20:
            err("task artifact too short/unfilled (%s/%s): %s" % (stage, task_dir.name, rel))
            continue
        name = Path(rel).name
        template_name = None
        check_h1 = True
        if name in REVIEW_REPORT_NAMES:
            template_name = "REVIEW.md"
            check_h1 = False
        elif name in ARTIFACT_TEMPLATE:
            template_name = ARTIFACT_TEMPLATE[name]
        if template_name:
            tp = ROOT / "templates" / template_name
            if not tp.is_file():
                err("template missing for artifact check: %s" % template_name)
                continue
            t_h1, t_h2 = heading_sets(tp.read_text(encoding="utf-8"))
            a_h1, a_h2 = heading_sets(text)
            if not a_h1:
                err("task artifact missing H1 (%s/%s): %s" % (stage, task_dir.name, rel))
            elif check_h1:
                expected_h1 = [h.replace("<task-name>", task_dir.name) for h in t_h1]
                if a_h1 != expected_h1:
                    err("task artifact H1 mismatch (%s/%s): %s expected %s got %s" % (
                        stage, task_dir.name, rel, expected_h1, a_h1))
            missing = [h for h in t_h2 if h not in a_h2]
            extra = [h for h in a_h2 if h not in t_h2]
            if missing:
                err("task artifact missing H2 (%s/%s): %s missing %s" % (stage, task_dir.name, rel, missing))
            if extra:
                err("task artifact unexpected H2 (%s/%s): %s extra %s" % (stage, task_dir.name, rel, extra))
    if len(errors) == before:
        print("PASS: task artifacts valid (%s/%s)" % (stage, task_dir.name))


def run_activation_scenario(name, project, tags, prompt, expect, not_expect=None):
    sys.path.insert(0, str(ROOT / "scripts"))
    import resolve_plugins as rp
    with tempfile.TemporaryDirectory(prefix="aidevflow-act-") as td:
        t = Path(td)
        (t / ".aiwf").mkdir()
        proj = "---\nproject: %s\ntags: []\nharness: generic\ngate_mode: standard\nknowledge_paths: [.aiwf/knowledge, knowledge]\n---\n" % project
        (t / ".aiwf" / "project.md").write_text(proj, encoding="utf-8")
        task = t / "tasks" / "demo"
        task.mkdir(parents=True)
        lines = ["---", "task: demo", "mode: %s" % prompt["mode"]]
        if prompt.get("change_kind"):
            lines.append("change_kind: %s" % prompt["change_kind"])
        if prompt.get("operator"):
            lines.append("operator: %s" % prompt["operator"])
        if prompt.get("variant"):
            lines.append("variant: %s" % prompt["variant"])
        if prompt.get("origin_task"):
            lines.append("origin_task: %s" % prompt["origin_task"])
        lines.append("tags: [%s]" % ", ".join(prompt.get("tags", [])))
        lines.append("pr_state: %s" % prompt.get("pr_state", "not_pushed"))
        lines += ["---", "", "# Task", ""]
        (task / "PROMPT.md").write_text("\n".join(lines), encoding="utf-8")
        try:
            lock = rp.resolve(task, t / ".aiwf" / "project.md", ROOT)
        except Exception as e:
            err("activation %s failed to resolve: %s" % (name, e))
            return
        active = {p["id"] for p in lock["plugins"]}
        missing = expect - active
        extra = (not_expect or set()) & active
        if missing:
            err("activation %s missing plugins: %s" % (name, sorted(missing)))
        if extra:
            err("activation %s unexpected plugins: %s" % (name, sorted(extra)))
        if prompt.get("operator"):
            op = lock.get("operator_pack") or {}
            if not op.get("path"):
                err("activation %s missing operator card for %s" % (name, prompt["operator"]))
        print("PASS: activation scenario %s -> %s" % (name, sorted(active)))


def check_activation():
    base_new = {"mode-feature-new", "personal-style"}
    gfv_new = base_new | {"gfv-scope-guard", "gfv-stateful-contract", "gfv-build-unit-test", "gfv-e2e-dual-run", "gfv-review-gates"}
    run_activation_scenario("gfv-rank-feature-new", "gfv", [], {
        "mode": "feature-new", "operator": "rank", "variant": "ROW_NUMBER",
        "tags": ["operator-development", "stateful"]}, gfv_new,
        {"mode-feature-modify", "gfv-review-response", "change-feature-removal", "commit-history-guard"})
    run_activation_scenario("gfv-expression-feature-new", "gfv", [], {
        "mode": "feature-new", "tags": ["expression-development"]},
        base_new | {"gfv-expression-guard", "gfv-build-unit-test", "gfv-e2e-dual-run", "gfv-review-gates"},
        {"gfv-scope-guard", "gfv-stateful-contract", "mode-feature-modify"})
    mod_base = {"mode-feature-modify", "personal-style", "commit-history-guard", "gfv-build-unit-test", "gfv-e2e-dual-run", "gfv-review-gates"}
    run_activation_scenario("gfv-rank-behavior-change", "gfv", [], {
        "mode": "feature-modify", "change_kind": "behavior-change", "operator": "rank",
        "variant": "ROW_NUMBER", "origin_task": "tasks/rank-origin",
        "tags": ["operator-development", "stateful"], "pr_state": "in_review"},
        mod_base | {"change-behavior-update", "gfv-scope-guard", "gfv-stateful-contract"},
        {"gfv-review-response", "change-feature-removal", "gfv-removal-check"})
    run_activation_scenario("gfv-rank-review-response", "gfv", [], {
        "mode": "feature-modify", "change_kind": "review-response", "operator": "rank",
        "variant": "ROW_NUMBER", "origin_task": "tasks/rank-origin",
        "tags": ["operator-development", "stateful"], "pr_state": "in_review"},
        mod_base | {"gfv-review-response", "gfv-scope-guard", "gfv-stateful-contract"},
        {"change-behavior-update", "change-feature-removal", "gfv-removal-check"})
    run_activation_scenario("gfv-rank-feature-removal", "gfv", [], {
        "mode": "feature-modify", "change_kind": "feature-removal", "operator": "rank",
        "variant": "ROW_NUMBER", "origin_task": "tasks/rank-origin",
        "tags": ["operator-development", "stateful"]},
        mod_base | {"change-feature-removal", "gfv-removal-check", "gfv-scope-guard", "gfv-stateful-contract"},
        {"gfv-review-response", "change-behavior-update"})
    run_activation_scenario("generic-feature-new", "demo", [], {
        "mode": "feature-new", "tags": []}, base_new,
        {"gfv-scope-guard", "gfv-build-unit-test", "mode-feature-modify", "commit-history-guard"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["core", "plugins", "skills", "cards", "artifacts", "activation", "all"])
    ap.add_argument("--task", default=None, help="task directory for runtime artifact checks (artifacts mode)")
    ap.add_argument("--stage", default=None, choices=VALID_STAGES, help="task stage for runtime artifact checks")
    args = ap.parse_args()
    if args.mode in ("core", "all"):
        check_core()
    if args.mode in ("plugins", "all"):
        check_plugins()
    if args.mode in ("skills", "all"):
        check_skills()
    if args.mode in ("cards", "all"):
        check_cards()
    if args.mode in ("artifacts", "all"):
        if args.mode == "artifacts" and args.task:
            if not args.stage:
                print("ERROR: --stage is required with --task", file=sys.stderr)
                return 2
            check_task_artifacts(args.task, args.stage)
        else:
            check_artifacts()
    if args.mode in ("activation", "all"):
        check_activation()
    if errors:
        print("FAILED: %d error(s)" % len(errors))
        return 1
    print("OK: %s check passed" % args.mode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
