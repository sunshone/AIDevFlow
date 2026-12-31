#!/usr/bin/env python3
"""AIDevFlow plugin resolver.

Reads project config (.aiwf/project.md), task prompt (PROMPT.md), plugin manifests
and operator knowledge cards; validates and resolves active plugins; writes
tasks/<task>/PLUGINS.md and plugins.lock.json.
"""
import argparse
import json
import re
import sys
from pathlib import Path

VALID_STAGES = ["intake", "spec", "design", "implement", "verify", "retro"]
VALID_KINDS = {"constraint", "check", "capability", "knowledge", "style", "operator"}
VALID_MODES = {"feature-new", "feature-modify"}
VALID_CHANGE_KINDS = {"", "review-response", "behavior-change", "feature-removal"}
VALID_PR_STATES = {"not_pushed", "in_review", "merged"}
VALID_RHYTHM = {"auto_until_gates", "confirm_each_stage"}


class ResolveError(Exception):
    pass


def parse_frontmatter(text):
    """Parse a simple YAML-like frontmatter block (key: value / inline lists)."""
    if not text.startswith("---"):
        return {}
    m = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not m:
        return {}
    data = {}
    for raw in m.group(1).splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            data[key] = [x.strip().strip("\"'") for x in inner.split(",") if x.strip()]
        else:
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            elif " #" in val:
                val = val.split(" #", 1)[0].strip()
            data[key] = val
    return data


def parse_version(v):
    nums = [int(x) for x in re.findall(r"\d+", v)[:3]]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums)


def satisfies(version, constraint):
    if not constraint:
        return True
    cur = parse_version(version)
    for tok in str(constraint).split():
        m = re.match(r"^(>=|<=|>|<|=)?\s*([0-9][0-9.]*)$", tok)
        if not m:
            raise ResolveError("invalid version constraint token: %s" % tok)
        op, ver = m.group(1) or "=", parse_version(m.group(2))
        ok = {
            ">=": cur >= ver, "<=": cur <= ver, ">": cur > ver,
            "<": cur < ver, "=": cur == ver,
        }[op]
        if not ok:
            return False
    return True


def load_project(path, warnings):
    p = Path(path)
    if not p.is_file():
        warnings.append("project config not found (%s); using defaults" % path)
        return {"project": "generic", "tags": [], "knowledge_paths": [".aiwf/knowledge", "knowledge"], "root": Path.cwd()}
    meta = parse_frontmatter(p.read_text(encoding="utf-8"))
    root = p.parent.parent if p.parent.name == ".aiwf" else p.parent
    cfg = {
        "project": meta.get("project", "generic") or "generic",
        "tags": meta.get("tags", []) if isinstance(meta.get("tags", []), list) else [],
        "knowledge_paths": meta.get("knowledge_paths", [".aiwf/knowledge", "knowledge"]) if isinstance(meta.get("knowledge_paths", []), list) else [".aiwf/knowledge", "knowledge"],
        "root": root,
        "meta": meta,
    }
    return cfg


def load_prompt(path):
    p = Path(path)
    if not p.is_file():
        raise ResolveError("PROMPT.md not found: %s" % path)
    meta = parse_frontmatter(p.read_text(encoding="utf-8"))
    mode = meta.get("mode", "feature-new") or "feature-new"
    change_kind = meta.get("change_kind", "") or ""
    if mode not in VALID_MODES:
        raise ResolveError("invalid mode: %s" % mode)
    if mode == "feature-new" and change_kind:
        raise ResolveError("feature-new must not set change_kind (got %s)" % change_kind)
    if mode == "feature-modify" and change_kind not in VALID_CHANGE_KINDS - {""}:
        raise ResolveError("feature-modify requires change_kind in %s" % sorted(VALID_CHANGE_KINDS - {""}))
    pr_state = meta.get("pr_state", "not_pushed") or "not_pushed"
    if pr_state not in VALID_PR_STATES:
        raise ResolveError("invalid pr_state: %s" % pr_state)
    origin_task = meta.get("origin_task", "") or ""
    if mode == "feature-modify" and not origin_task:
        raise ResolveError("feature-modify requires origin_task (original task dir/PR/branch)")
    rhythm = meta.get("execution_rhythm", "auto_until_gates") or "auto_until_gates"
    if rhythm not in VALID_RHYTHM:
        raise ResolveError("invalid execution_rhythm: %s" % rhythm)
    tags = meta.get("tags", [])
    if not isinstance(tags, list):
        tags = [tags] if tags else []
    excl = meta.get("exclude_plugins", [])
    if not isinstance(excl, list):
        excl = [excl] if excl else []
    return {
        "task": meta.get("task", "") or Path(path).parent.name,
        "mode": mode,
        "change_kind": change_kind,
        "operator": meta.get("operator", "") or "",
        "variant": meta.get("variant", "") or "",
        "tags": tags,
        "pr_state": pr_state,
        "origin_task": origin_task,
        "execution_rhythm": rhythm,
        "exclude_plugins": excl,
        "meta": meta,
    }


def load_plugins(workflow_root, project_root):
    dirs = []
    overlay = project_root / ".aiwf" / "plugins"
    if overlay.is_dir():
        dirs.append(("project", overlay))
    dirs.append(("workflow", workflow_root / "plugins"))
    found = {}
    for source, d in dirs:
        if not d.is_dir():
            continue
        for pdir in sorted(d.iterdir()):
            mf = pdir / "plugin.json"
            if not pdir.is_dir() or not mf.is_file():
                continue
            try:
                manifest = json.loads(mf.read_text(encoding="utf-8"))
            except Exception as e:
                raise ResolveError("invalid JSON in %s: %s" % (mf, e))
            pid = manifest.get("id")
            if not pid:
                raise ResolveError("plugin missing id: %s" % mf)
            if pid in found:
                continue  # higher-priority source already provided this id
            manifest["_dir"] = str(pdir)
            manifest["_source"] = source
            found[pid] = manifest
    return found


def validate_plugin(manifest, core_version):
    pid = manifest.get("id", "?")
    for key in ("id", "name", "version", "core", "kind", "stages", "when", "skill"):
        if key not in manifest:
            raise ResolveError("plugin %s missing required field: %s" % (pid, key))
    if manifest["kind"] not in VALID_KINDS:
        raise ResolveError("plugin %s invalid kind: %s" % (pid, manifest["kind"]))
    if not isinstance(manifest["stages"], list) or not manifest["stages"]:
        raise ResolveError("plugin %s stages must be a non-empty list" % pid)
    for st in manifest["stages"]:
        if st not in VALID_STAGES:
            raise ResolveError("plugin %s invalid stage: %s" % (pid, st))
    if not isinstance(manifest["when"], dict):
        raise ResolveError("plugin %s when must be an object" % pid)
    if "optional" in manifest and not isinstance(manifest["optional"], bool):
        raise ResolveError("plugin %s optional must be boolean" % pid)
    if not satisfies(core_version, manifest["core"]):
        raise ResolveError("plugin %s requires core %s, got %s" % (pid, manifest["core"], core_version))
    pdir = Path(manifest["_dir"])
    if not (pdir / manifest["skill"]).is_file():
        raise ResolveError("plugin %s skill file missing: %s" % (pid, manifest["skill"]))
    for ref in manifest.get("references", []) or []:
        if not (pdir / ref).is_file():
            raise ResolveError("plugin %s reference missing: %s" % (pid, ref))
    for chk in manifest.get("checks", []) or []:
        for key in ("id", "type", "file", "severity"):
            if key not in chk:
                raise ResolveError("plugin %s check missing %s" % (pid, key))
        if chk["type"] not in ("script", "checklist"):
            raise ResolveError("plugin %s check %s invalid type" % (pid, chk["id"]))
        if chk["severity"] not in ("blocker", "warn"):
            raise ResolveError("plugin %s check %s invalid severity" % (pid, chk["id"]))
        if not (pdir / chk["file"]).is_file():
            raise ResolveError("plugin %s check file missing: %s" % (pid, chk["file"]))
        for st in chk.get("stages", []):
            if st not in VALID_STAGES:
                raise ResolveError("plugin %s check %s invalid stage: %s" % (pid, chk["id"], st))
    for gate in manifest.get("action_gates", []) or []:
        for key in ("id", "action", "confirm"):
            if key not in gate:
                raise ResolveError("plugin %s action_gate missing %s" % (pid, key))
    for req in manifest.get("requires", []) or []:
        if not isinstance(req, str):
            raise ResolveError("plugin %s requires entries must be strings" % pid)


def when_matches(when, ctx):
    if not when:
        return True
    for key, expected in when.items():
        vals = expected if isinstance(expected, list) else [expected]
        if key == "project":
            if ctx["project"] not in vals:
                return False
        elif key == "tags":
            if not all(t in ctx["tags"] for t in vals):
                return False
        elif key in ("mode", "change_kind", "operator", "pr_state", "harness"):
            if ctx.get(key, "") not in vals:
                return False
        else:
            return False
    return True


def find_operator_card(operator, cfg, workflow_root):
    if not operator:
        return None
    candidates = []
    for kp in cfg["knowledge_paths"]:
        base = Path(kp)
        if not base.is_absolute():
            base = cfg["root"] / base
        candidates.append(base)
    candidates.append(workflow_root / "knowledge")
    seen = set()
    for base in candidates:
        key = str(base)
        if key in seen:
            continue
        seen.add(key)
        card = base / "operators" / operator / "card.md"
        if card.is_file():
            meta = parse_frontmatter(card.read_text(encoding="utf-8"))
            return {
                "operator": operator,
                "path": str(card),
                "status": meta.get("status", "draft") or "draft",
                "operator_kind": meta.get("operator_kind", "") or "",
                "family": meta.get("family", "") or "",
                "verified_at": meta.get("verified_at", ""),
                "source_commit": meta.get("source_commit", ""),
                "variants": meta.get("variants", []),
            }
    return {"operator": operator, "path": None, "status": "missing", "operator_kind": "", "family": "", "verified_at": "", "source_commit": "", "variants": []}


def resolve(task_dir, project_path, workflow_root, prompt_path=None):
    task_dir = Path(task_dir)
    workflow_root = Path(workflow_root).resolve()
    core_version = (workflow_root / "VERSION").read_text(encoding="utf-8").strip()
    warnings = []
    cfg = load_project(project_path, warnings)
    prompt = load_prompt(prompt_path or (task_dir / "PROMPT.md"))
    plugins = load_plugins(workflow_root, cfg["root"])
    for manifest in plugins.values():
        validate_plugin(manifest, core_version)

    task_tags = list(dict.fromkeys(list(cfg["tags"]) + list(prompt["tags"])))
    ctx = {
        "project": cfg["project"],
        "tags": task_tags,
        "mode": prompt["mode"],
        "change_kind": prompt["change_kind"],
        "operator": prompt["operator"],
        "pr_state": prompt["pr_state"],
        "harness": cfg["meta"].get("harness", ""),
    }
    excludes = set(prompt.get("exclude_plugins", []))
    for pid in sorted(excludes):
        if pid not in plugins:
            raise ResolveError("exclude_plugins references unknown plugin: %s" % pid)
    candidates = {}
    for pid, manifest in plugins.items():
        if when_matches(manifest.get("when", {}), ctx):
            if pid in excludes and manifest.get("optional"):
                continue
            candidates[pid] = manifest
    # dependency closure
    active = dict(candidates)
    changed = True
    while changed:
        changed = False
        for pid in list(active):
            for req in active[pid].get("requires", []) or []:
                if req not in plugins:
                    raise ResolveError("plugin %s requires missing plugin: %s" % (pid, req))
                if req not in active:
                    active[req] = plugins[req]
                    changed = True
    # an excluded plugin must not be required directly or via requires closure
    for pid in sorted(excludes):
        if pid in active:
            raise ResolveError("plugin %s is required (or required by another active plugin) and cannot be excluded" % pid)
    # conflicts
    for pid, manifest in active.items():
        for c in manifest.get("conflicts", []) or []:
            if c in active:
                raise ResolveError("plugin %s conflicts with active plugin %s" % (pid, c))
    # operator card
    op = find_operator_card(prompt["operator"], cfg, workflow_root)
    if op:
        if op["status"] == "missing":
            warnings.append("operator card missing for %s; run research-operator-card before design" % prompt["operator"])
        elif op["status"] != "verified":
            warnings.append("operator card %s is %s; must be verified before design" % (prompt["operator"], op["status"]))
        card_variants = op.get("variants") or []
        if card_variants:
            if prompt["variant"] and prompt["variant"] not in card_variants:
                raise ResolveError("variant '%s' is not in operator card '%s' variants: %s" % (
                    prompt["variant"], prompt["operator"], ", ".join(card_variants)))
            if not prompt["variant"]:
                warnings.append("variant not selected; operator card '%s' offers variants: %s" % (
                    prompt["operator"], ", ".join(card_variants)))

    mode_plugins = [pid for pid, m in active.items() if "task_modes" in m and prompt["mode"] in m["task_modes"]]
    if not mode_plugins:
        raise ResolveError("no active mode plugin for task mode: %s" % prompt["mode"])

    required_artifacts = {"PROMPT.md", "PLUGINS.md", "TASK_STATE.md", "PROGRESS.md", "USER_GATES.md",
                          "SPEC.md", "DESIGN.md", "IMPLEMENTATION.md", "VERIFY.md", "REVIEW.md", "PR.md", "SUMMARY.md"}
    action_gates = []
    for pid in sorted(active):
        m = active[pid]
        for a in m.get("required_artifacts", []) or []:
            required_artifacts.add(a)
        for g in m.get("action_gates", []) or []:
            g2 = dict(g)
            g2["plugin"] = pid
            action_gates.append(g2)

    stage_policies = {}

    def policy_order(pid):
        m = active[pid]
        specific = "change_kind" in (m.get("when", {}) or {})
        return (1 if specific else 0, pid)

    for pid in sorted(active, key=policy_order):
        m = active[pid]
        for mode, pol in (m.get("stage_policy", {}) or {}).items():
            if mode == prompt["mode"]:
                stage_policies.update(pol or {})

    checks_by_stage = {st: [] for st in VALID_STAGES}
    for pid in sorted(active):
        m = active[pid]
        pdir = Path(m["_dir"])
        for chk in m.get("checks", []) or []:
            for st in chk.get("stages", []) or []:
                checks_by_stage[st].append({
                    "plugin": pid,
                    "id": chk["id"],
                    "type": chk["type"],
                    "file": str((pdir / chk["file"]).resolve()),
                    "rel_file": chk["file"],
                    "severity": chk["severity"],
                })

    active_list = []
    for pid in sorted(active):
        m = active[pid]
        active_list.append({
            "id": pid,
            "name": m.get("name", pid),
            "version": m.get("version", ""),
            "kind": m.get("kind", ""),
            "source": m.get("_source", ""),
            "dir": m.get("_dir", ""),
            "optional": bool(m.get("optional", False)),
            "stages": m.get("stages", []),
            "skill": str((Path(m["_dir"]) / m["skill"]).resolve()),
            "scripts": [str((Path(m["_dir"]) / sc).resolve()) for sc in (m.get("scripts", []) or [])],
            "requires": m.get("requires", []),
            "checks": m.get("checks", []),
        })

    lock = {
        "task": prompt["task"],
        "mode": prompt["mode"],
        "change_kind": prompt["change_kind"],
        "operator": prompt["operator"],
        "variant": prompt["variant"],
        "pr_state": prompt["pr_state"],
        "origin_task": prompt["origin_task"],
        "execution_rhythm": prompt["execution_rhythm"],
        "exclude_plugins": sorted(excludes),
        "project": cfg["project"],
        "tags": task_tags,
        "harness": ctx["harness"],
        "core_version": core_version,
        "plugins": active_list,
        "operator_pack": op,
        "required_artifacts": sorted(required_artifacts),
        "action_gates": action_gates,
        "stage_policies": stage_policies,
        "checks_by_stage": checks_by_stage,
        "warnings": warnings,
    }
    write_outputs(task_dir, lock)
    return lock


def write_outputs(task_dir, lock):
    task_dir = Path(task_dir)
    task_dir.mkdir(parents=True, exist_ok=True)
    (task_dir / "plugins.lock.json").write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = []
    lines.append("# PLUGINS — %s" % lock["task"])
    lines.append("")
    lines.append("> 由 `scripts/resolve_plugins.py` 生成；修改插件条件/版本后重新解析。")
    lines.append("")
    lines.append("| 项 | 值 |")
    lines.append("|---|---|")
    lines.append("| task_mode | `%s` |" % lock["mode"])
    lines.append("| change_kind | `%s` |" % (lock["change_kind"] or "—"))
    lines.append("| operator | `%s` |" % (lock["operator"] or "—"))
    lines.append("| variant | `%s` |" % (lock.get("variant") or "—"))
    lines.append("| pr_state | `%s` |" % lock["pr_state"])
    lines.append("| origin_task | `%s` |" % (lock.get("origin_task") or "—"))
    lines.append("| execution_rhythm | `%s` |" % (lock.get("execution_rhythm") or "auto_until_gates"))
    lines.append("| project | `%s` |" % lock["project"])
    lines.append("| tags | %s |" % (", ".join("`%s`" % t for t in lock["tags"]) or "—"))
    lines.append("| core_version | `%s` |" % lock["core_version"])
    lines.append("")
    lines.append("## Active plugins")
    lines.append("")
    lines.append("| id | version | kind | source | stages | 类型 | scripts |")
    lines.append("|---|---|---|---|---|---|---|")
    for p in lock["plugins"]:
        scr = "; ".join(Path(x).name for x in p.get("scripts", [])) or "—"
        lines.append("| `%s` | %s | %s | %s | %s | %s | %s |" % (p["id"], p["version"], p["kind"], p["source"], ", ".join(p["stages"]), "optional" if p.get("optional") else "required", scr))
    lines.append("")
    lines.append("## Operator pack")
    lines.append("")
    op = lock.get("operator_pack")
    if not op:
        lines.append("- 未指定 operator")
    else:
        lines.append("- operator: `%s`" % op["operator"])
        lines.append("- path: `%s`" % (op["path"] or "missing"))
        lines.append("- status: `%s` (verified_at: %s, source_commit: %s)" % (op["status"], op["verified_at"] or "—", op["source_commit"] or "—"))
    lines.append("")
    lines.append("## Required artifacts")
    lines.append("")
    lines.append("- " + ", ".join("`%s`" % a for a in lock["required_artifacts"]))
    lines.append("")
    lines.append("## Checks by stage")
    lines.append("")
    for st in VALID_STAGES:
        items = lock["checks_by_stage"].get(st, [])
        if not items:
            continue
        lines.append("### %s" % st)
        lines.append("")
        for c in items:
            lines.append("- [%s] `%s` / `%s` (%s) → `%s`" % (c["severity"], c["plugin"], c["id"], c["type"], c["file"]))
        lines.append("")
    lines.append("## Action gates")
    lines.append("")
    if not lock["action_gates"]:
        lines.append("- 无")
    else:
        for g in lock["action_gates"]:
            lines.append("- `%s` (%s): %s — 确认要求：%s" % (g["id"], g["plugin"], g["action"], g["confirm"]))
    lines.append("")
    if lock["warnings"]:
        lines.append("## Warnings")
        lines.append("")
        for w in lock["warnings"]:
            lines.append("- %s" % w)
        lines.append("")
    (task_dir / "PLUGINS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Resolve AIDevFlow plugins for a task")
    ap.add_argument("--task", required=True, help="task directory")
    ap.add_argument("--project", default=".aiwf/project.md", help="project config file")
    ap.add_argument("--prompt", default=None, help="prompt file (default: <task>/PROMPT.md)")
    ap.add_argument("--workflow-root", default=None, help="AIDevFlow repo root")
    args = ap.parse_args(argv)
    workflow_root = Path(args.workflow_root).resolve() if args.workflow_root else Path(__file__).resolve().parent.parent
    try:
        lock = resolve(args.task, args.project, workflow_root, args.prompt)
    except ResolveError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 1
    print("resolved %d plugins for %s (mode=%s%s)" % (
        len(lock["plugins"]), lock["task"], lock["mode"],
        ", change_kind=" + lock["change_kind"] if lock["change_kind"] else ""))
    for w in lock["warnings"]:
        print("WARN: %s" % w, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
