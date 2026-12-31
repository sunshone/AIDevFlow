#!/usr/bin/env python3
"""Intake selection gate helpers for AIDevFlow.

prepare: build a human-readable choice sheet (AI-analyzed defaults + alternatives)
         under .aiwf/intake/<task>/INTAKE_CHOICES.{md,json}.
confirm: validate human selections/overrides and write INTAKE_DECISIONS.{md,json};
         start_task/new_task only accepts a confirmed decisions file.

This script never creates a task by itself. Human confirmation is mandatory.
"""
import argparse
import datetime
import json
import re
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import resolve_plugins as rp  # noqa: E402
from init_project import is_stub_command  # noqa: E402

VALID_MODES = ["feature-new", "feature-modify"]
VALID_CHANGE = ["review-response", "behavior-change", "feature-removal"]
VALID_PR = ["not_pushed", "in_review", "merged"]
VALID_RHYTHM = ["auto_until_gates", "confirm_each_stage"]
MODE_OPTIONS = [
    "feature-new",
    "feature-modify / review-response",
    "feature-modify / behavior-change",
    "feature-modify / feature-removal",
]
REPLY_MARK = "# aidevflow-reply"
ACCEPT_ALL = ["1", "使用默认", "确认全部", "确认"]
CANCEL_WORDS = ["取消"]


def read_choices_reply(choices_md):
    if not choices_md.is_file():
        return None
    in_block = False
    for raw in choices_md.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line == "```yaml":
            in_block = True
            continue
        if not in_block:
            continue
        if line.startswith("```"):
            in_block = False
            continue
        if line == REPLY_MARK:
            continue
        if line.startswith("#") or not line.startswith("reply:"):
            continue
        val = line.split(":", 1)[1].strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        return val.strip()
    return ""


def parse_choices_reply(text):
    """Return (cancelled, overrides) or raise ValueError on an unreadable reply."""
    s = (text or "").strip()
    if not s:
        raise ValueError("回复栏为空：请在 INTAKE_CHOICES.md 的回复栏填写 reply 后再回复“继续”")
    if s in CANCEL_WORDS:
        return True, {}
    parts = [p.strip() for p in re.split(r"[；;\n]", s) if p.strip()]
    out = {}
    for part in parts:
        if part == "确认":
            continue
        if part in ACCEPT_ALL and len(parts) == 1:
            return False, {}
        m = re.match(r"^改\s*(\d+)\s*=\s*(.+)$", part)
        if not m:
            raise ValueError("无法识别的回复内容：%s（可填“使用默认”或“改 N=值”，N 为 1-6）" % part)
        num, val = int(m.group(1)), m.group(2).strip()
        if num in out:
            raise ValueError("回复中第 %d 项重复：%s" % (num, part))
        out[num] = val
    for num in out:
        if num not in (1, 2, 3, 4, 5, 6):
            raise ValueError("回复中第 %d 项不存在（可修改项为 1-6）" % num)
    return False, out


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def project_root(project_path):
    p = Path(project_path)
    return p.resolve().parent.parent if p.resolve().parent.name == ".aiwf" else p.resolve().parent


def infer_tags(project, workflow_root, operator):
    cfg = rp.load_project(project, [])
    if cfg.get("project") != "gfv" or not operator:
        return []
    op = rp.find_operator_card(operator, cfg, Path(workflow_root))
    kind = (op or {}).get("operator_kind", "") or ""
    if kind == "expression":
        return ["expression-development"]
    tags = ["operator-development"]
    if kind:
        tags.append(kind)
    return tags


def config_warnings(project):
    out = []
    cfg = rp.load_project(project, [])
    meta = cfg.get("meta", {}) or {}
    if cfg.get("project", "generic") == "generic":
        out.append("project 配置仍为 generic：领域插件不会激活；请先运行 init_project.py --write 自动探测或填写 project")
    if (meta.get("harness", "") or "generic") == "generic":
        out.append("project.md 的 harness 为 generic：请填写实际 harness（opencode/claude/codex/generic）或运行 init_project.py --write")
    root = cfg.get("root") or project_root(project)
    empty = [k for k in ("build_cmd", "format_cmd", "test_cmd", "e2e_cmd")
             if not str(meta.get(k, "") or "").strip() or is_stub_command(root, meta.get(k))]
    if empty:
        out.append("project.md 命令为空或为未配置 stub：%s；请让 AI 用 configure-project 技能检查项目并起草命令候选，经你确认后自动写入 .aiwf/project.md 命令字段或项目脚本（GFV 项目可直接使用插件脚本；init_project 会自动接入）；否则 implement/verify 无法自动执行" % ", ".join(empty))
    return out


def prompt_text(fields, exclude=None):
    tags = fields.get("tags", [])
    lines = [
        "---",
        "task: %s" % fields.get("task", ""),
        "mode: %s" % fields.get("mode", "feature-new"),
        "change_kind: %s" % (fields.get("change_kind", "") or ""),
        "operator: %s" % (fields.get("operator", "") or ""),
        "variant: %s" % (fields.get("variant", "") or ""),
        "tags: [%s]" % ", ".join(tags),
        "pr_state: %s" % (fields.get("pr_state", "not_pushed") or "not_pushed"),
        "origin_task: %s" % (fields.get("origin_task", "") or ""),
        "execution_rhythm: %s" % (fields.get("execution_rhythm") or "auto_until_gates"),
    ]
    if exclude:
        lines.append("exclude_plugins: [%s]" % ", ".join(exclude))
    lines += ["---", "", "# 任务 prompt — %s" % fields.get("task", ""), ""]
    if fields.get("variant"):
        lines.append("- 变体：%s" % fields["variant"])
    lines += [
        "- 目标：%s" % (fields.get("goal") or ""),
        "- 验证：%s" % (fields.get("verify") or ""),
        "- 验收：%s" % (fields.get("accept") or ""),
        "- 补充：%s" % (fields.get("note") or ""),
        "",
        "按已安装的 AIDevFlow 工作流推进，从 intake/spec 阶段开始。",
        "",
    ]
    return "\n".join(lines)


def preview_resolve(project, workflow_root, fields, exclude=None):
    with tempfile.TemporaryDirectory(prefix="aidevflow-intake-") as td:
        task = Path(td) / "tasks" / fields["task"]
        task.mkdir(parents=True)
        (task / "PROMPT.md").write_text(prompt_text(fields, exclude), encoding="utf-8")
        lock = rp.resolve(task, project, workflow_root)
        return lock


def write_choices(args, workflow_root):
    fields = {
        "task": args.task,
        "mode": args.mode,
        "change_kind": args.change_kind or "",
        "operator": args.operator or "",
        "tags": ([x.strip() for x in (args.tags or "").split(",") if x.strip()]
                 if (args.tags or "").strip() else infer_tags(args.project, workflow_root, args.operator or "")),
        "pr_state": args.pr_state or "not_pushed",
        "origin_task": args.origin_task or "",
        "variant": args.variant or "",
        "goal": args.goal or "",
        "verify": args.verify or "",
        "accept": args.accept or "",
        "note": args.note or "",
        "execution_rhythm": "auto_until_gates",
    }
    try:
        lock = preview_resolve(args.project, workflow_root, fields, [])
    except rp.ResolveError as e:
        print("ERROR: cannot build choices: %s" % e, file=sys.stderr)
        return 1
    plugins = lock["plugins"]
    required = [p["id"] for p in plugins if not p.get("optional")]
    optional = [p["id"] for p in plugins if p.get("optional")]
    op = lock.get("operator_pack") or None
    variants = []
    if op:
        variants = op.get("variants") or []
    card_disp = "none"
    if fields["operator"]:
        card_disp = "ready" if (op and op.get("status") == "verified") else "research"
    rationale_mode = "AI 根据自然语言任务与项目/算子上下文建议默认模式；改变模式会改变流程、插件与产物"
    choices = {
        "task": args.task,
        "prepared_at": now(),
        "status": "pending_user_selection",
        "project": lock.get("project"),
        "inferred": fields,
        "ai_defaults": {
            "mode": fields["mode"],
            "change_kind": fields["change_kind"],
            "operator": fields["operator"],
            "variant": fields["variant"],
            "card_disposition": card_disp,
            "tags": fields["tags"],
            "pr_state": fields["pr_state"],
            "origin_task": fields["origin_task"],
            "execution_rhythm": "auto_until_gates",
            "plugins_required": required,
            "plugins_optional": optional,
            "operator_pack": op,
        },
        "options": {
            "modes": MODE_OPTIONS,
            "execution_rhythm": VALID_RHYTHM,
            "card_disposition": ["research", "ready", "none"],
            "operator_variants": variants,
        },
        "warnings": (lock.get("warnings", []) or []) + config_warnings(args.project),
        "project_config": {"project": lock.get("project"), "harness": (rp.load_project(args.project, []).get("meta", {}) or {}).get("harness", "")},
        "rationale": {
            "mode": rationale_mode,
            "operator": "AI 依据自然语言、项目配置与 knowledge/operators 算子卡选择",
            "plugins": "由 resolve_plugins.py 按 project/tags/mode/change_kind/operator/pr_state 预计算；必需不可取消，optional 可去掉",
            "card": "按算子卡 status 决定是否先执行 research-operator-card（draft/stale 不得进 design）",
        },
    }
    out_dir = project_root(args.project) / ".aiwf" / "intake" / args.task
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "INTAKE_CHOICES.json").write_text(json.dumps(choices, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = render_choices_md(choices)
    (out_dir / "INTAKE_CHOICES.md").write_text(md, encoding="utf-8")
    print("CHOICES_FILE=%s" % (out_dir / "INTAKE_CHOICES.md"))
    print("CHOICES_JSON=%s" % (out_dir / "INTAKE_CHOICES.json"))
    print()
    print(md)
    return 0


def render_choices_md(c):
    d = c["ai_defaults"]
    inf = c["inferred"]
    lines = [
        "# INTAKE_CHOICES — %s" % c["task"],
        "",
        "> 状态：`pending_user_selection`。本选择单必须由用户显式选择或确认后，才允许创建任务；未确认不创建任务、不推进。",
        "> 生成时间：%s；AI 默认项均带依据，你可直接回复“1/使用默认”或逐项修改。" % c["prepared_at"],
        "",
        "| # | 决策项 | AI 默认（★） | 备选/说明 | 依据 |",
        "|---|---|---|---|---|",
        "| 1 | 任务模式 | ★ `%s`%s | %s | %s |" % (
            d["mode"], (" / `%s`" % d["change_kind"]) if d["change_kind"] else "",
            " / ".join("`%s`" % m for m in MODE_OPTIONS), c["rationale"]["mode"]),
        "| 2 | 算子 / 变体 | ★ `%s` / `%s` | 变体候选：%s；一任务一变体 | %s |" % (
            d["operator"] or "（未指定）", d["variant"] or "（待选择）",
            ", ".join("`%s`" % v for v in (c["options"].get("operator_variants") or [])) or "见算子卡",
            c["rationale"]["operator"]),
        "| 3 | 项目 / tags | ★ project=`%s`；tags=%s | 可在确认时修改 | 项目配置 + 自然语言/算子卡推导 |" % (
            c["project"], ", ".join("`%s`" % t for t in d["tags"]) or "—"),
        "| 4 | 激活插件 | ★ 必需：%s；可选：%s | 必需不可取消；可选默认启用可去掉 | %s |" % (
            ", ".join("`%s`" % p for p in d["plugins_required"]) or "—",
            ", ".join("`%s`" % p for p in d["plugins_optional"]) or "无", c["rationale"]["plugins"]),
        "| 5 | 算子卡 / 前置 | ★ %s（处置：`%s`） | %s；可选处置：`research` / `ready` / `none` | %s |" % (
            card_plan_text(d.get("operator_pack")), d.get("card_disposition", "—"),
            card_status_text(d.get("operator_pack")), c["rationale"]["card"]),
        "| 6 | 执行节奏 | ★ `auto_until_gates` | 或 `confirm_each_stage` | 默认在固定用户门禁 1/2/3/action gates 停下 |",
        "",
        "## 必需 / 可选插件说明",
        "",
        "- 必需插件（不可取消）：%s" % (", ".join("`%s`" % p for p in d["plugins_required"]) or "—"),
        "- 可选插件（默认启用，可去掉）：%s" % (", ".join("`%s`" % p for p in d["plugins_optional"]) or "无"),
    ]
    if c.get("warnings"):
        lines += ["", "## 提示", ""] + ["- %s" % w for w in c["warnings"]]
    lines += [
        "",
        "## 回复方式（二选一）",
        "",
        "方式一（推荐）：填写下方“回复栏”，然后回到会话回复 `继续`。",
        "方式二：直接在会话中回复，例如 `使用默认` 或 `改 5=none；改 4=去掉 personal-style；确认`。",
        "两种方式都使用时以回复栏为准；未回复或回复 `取消` 时任务不创建、流程不推进。",
        "",
        "## 回复栏",
        "",
        "只修改下面代码块中 `reply:` 后引号内的内容，其余行保持不变：",
        "",
        "```yaml",
        REPLY_MARK,
        '# 示例 1（全部采用 AI 默认）：reply: "使用默认"',
        '# 示例 2（逐项修改）：reply: "改 5=none；改 4=去掉 personal-style；确认"',
        '# 示例 3（修改多项）：reply: "改 6=confirm_each_stage；改 2=ROW_NUMBER；确认"',
        'reply: ""',
        "```",
        "",
        "可修改的项：`1=任务模式`、`2=算子/变体`、`3=tags`、`4=去掉 <可选插件>`、`5=算子卡处置(research/ready/none)`、`6=执行节奏(auto_until_gates/confirm_each_stage)`；未提到的项采用 AI 默认。",
        "",
        "确认后由 `intake_select.py confirm --from-choices` 生成 `INTAKE_DECISIONS.md/json`，再由 `start_task.py`（或 `new_task.py --decisions`）建任务。",
    ]
    return "\n".join(lines) + "\n"


def card_plan_text(op):
    if not op:
        return "未指定算子包"
    if op.get("status") == "verified":
        return "卡片已 verified，可直接进入 spec"
    return "先执行 research-operator-card 并核实为 verified，再进入 spec"


def card_status_text(op):
    if not op:
        return "未指定 operator"
    return "path=`%s` status=`%s`" % (op.get("path") or "missing", op.get("status") or "missing")


def apply_choices_reply(args, overrides):
    for num, val in overrides.items():
        if num == 1:
            mode, _, change = val.partition(":")
            mode = mode.strip()
            change = change.strip()
            if mode not in VALID_MODES or (change and change not in VALID_CHANGE):
                raise ValueError("第 1 项无法识别：%s（可选 %s）" % (val, " / ".join(MODE_OPTIONS)))
            if mode == "feature-new" and change:
                raise ValueError("feature-new 不带 change_kind：%s" % val)
            args.mode, args.change_kind = mode, change
        elif num == 2:
            op, _, variant = val.partition("/")
            if variant:
                args.variant = variant.strip()
                if op.strip():
                    args.operator = op.strip()
            else:
                args.variant = val
        elif num == 3:
            args.tags = ",".join(x.strip() for x in val.split(",") if x.strip())
        elif num == 4:
            m = re.match(r"^去掉\s*(.+)$", val)
            if not m:
                raise ValueError("第 4 项只支持“去掉 <可选插件>”：%s" % val)
            args.drop_plugin = [x.strip() for x in m.group(1).split(",") if x.strip()]
        elif num == 5:
            if val not in ("research", "ready", "none"):
                raise ValueError("第 5 项无法识别：%s（可选 research / ready / none）" % val)
            args.card_disposition = val
        elif num == 6:
            if val not in VALID_RHYTHM:
                raise ValueError("第 6 项无法识别：%s（可选 %s）" % (val, " / ".join(VALID_RHYTHM)))
            args.execution_rhythm = val


def confirm(args, workflow_root):
    project_root_dir = project_root(args.project)
    intake_dir = project_root_dir / ".aiwf" / "intake" / args.task
    choices_path = intake_dir / "INTAKE_CHOICES.json"
    if not choices_path.is_file():
        print("ERROR: choices file not found: %s (run prepare first)" % choices_path, file=sys.stderr)
        return 2
    choices = json.loads(choices_path.read_text(encoding="utf-8"))
    if args.from_choices:
        reply_text = read_choices_reply(choices_path.with_name("INTAKE_CHOICES.md"))
        if reply_text is None:
            print("ERROR: choices sheet not found: %s (run prepare first)" % choices_path.with_name("INTAKE_CHOICES.md"), file=sys.stderr)
            return 2
        try:
            cancelled, overrides = parse_choices_reply(reply_text)
        except ValueError as e:
            print("ERROR: %s; no confirmation, no task creation" % e, file=sys.stderr)
            return 2
        if cancelled:
            print("CANCELLED: user replied \"取消\" in the choices sheet; task not created")
            return 3
        try:
            apply_choices_reply(args, overrides)
        except ValueError as e:
            print("ERROR: %s; no confirmation, no task creation" % e, file=sys.stderr)
            return 2
        args.reply = reply_text
        args.reply_file = ""
    reply = args.reply or ""
    if args.reply_file:
        rf = Path(args.reply_file)
        if not rf.is_file():
            print("ERROR: reply file not found: %s" % rf, file=sys.stderr)
            return 2
        reply = rf.read_text(encoding="utf-8")
    reply = (reply or "").strip()
    if not reply:
        print("ERROR: human reply is required (use --reply or --reply-file); no confirmation, no task creation", file=sys.stderr)
        return 2
    inf = dict(choices.get("inferred", {}))
    defaults = dict(choices.get("ai_defaults", {}))
    # base from AI defaults / inferred
    def pick(name, default):
        v = getattr(args, name, None)
        return default if v is None else v
    fields = {
        "task": args.task,
        "mode": pick("mode", defaults.get("mode", inf.get("mode", "feature-new"))),
        "change_kind": pick("change_kind", defaults.get("change_kind", inf.get("change_kind", ""))),
        "operator": pick("operator", defaults.get("operator", inf.get("operator", ""))),
        "tags": (defaults.get("tags", inf.get("tags", [])) if args.tags is None
                 else [x.strip() for x in args.tags.split(",") if x.strip()]),
        "pr_state": pick("pr_state", defaults.get("pr_state", inf.get("pr_state", "not_pushed"))),
        "origin_task": pick("origin_task", defaults.get("origin_task", inf.get("origin_task", ""))),
        "variant": pick("variant", defaults.get("variant", inf.get("variant", ""))),
        "goal": pick("goal", inf.get("goal", "")),
        "verify": pick("verify", inf.get("verify", "")),
        "accept": pick("accept", inf.get("accept", "")),
        "note": pick("note", inf.get("note", "")),
        "execution_rhythm": pick("execution_rhythm", defaults.get("execution_rhythm", "auto_until_gates")),
    }
    card_disp = args.card_disposition
    if card_disp is None:
        if args.operator is not None and args.operator != defaults.get("operator"):
            card_disp = None
        else:
            card_disp = defaults.get("card_disposition")
    if args.tags is None and args.operator is not None and args.operator != defaults.get("operator"):
        fields["tags"] = infer_tags(args.project, workflow_root, args.operator)
    if fields["mode"] not in VALID_MODES:
        print("ERROR: invalid mode: %s" % fields["mode"], file=sys.stderr)
        return 2
    if fields["execution_rhythm"] not in VALID_RHYTHM:
        print("ERROR: invalid execution_rhythm: %s" % fields["execution_rhythm"], file=sys.stderr)
        return 2
    dropped = list(dict.fromkeys(args.drop_plugin or []))
    try:
        lock = preview_resolve(args.project, workflow_root, fields, dropped)
    except rp.ResolveError as e:
        print("ERROR: selection invalid: %s" % e, file=sys.stderr)
        return 2
    op = lock.get("operator_pack") or {}
    status = op.get("status") if fields["operator"] else None
    card_variants = op.get("variants") or []
    if not fields["operator"]:
        card_disp = "none"
    else:
        if card_disp is None:
            card_disp = "ready" if status == "verified" else "research"
        if card_disp not in ("research", "ready"):
            print("ERROR: invalid card_disposition for operator task: %s (use research or ready)" % card_disp, file=sys.stderr)
            return 2
        if status != "verified" and card_disp == "ready":
            print("ERROR: operator card '%s' status=%s; cannot set card_disposition=ready (must be research)" % (
                fields["operator"], status), file=sys.stderr)
            return 2
        if card_variants:
            if not fields["variant"]:
                print("ERROR: variant is required for operator '%s'; options: %s" % (
                    fields["operator"], ", ".join(card_variants)), file=sys.stderr)
                return 2
            if fields["variant"] not in card_variants:
                print("ERROR: variant '%s' is not in operator card '%s' variants: %s" % (
                    fields["variant"], fields["operator"], ", ".join(card_variants)), file=sys.stderr)
                return 2
    fields["card_disposition"] = card_disp
    plugins = lock["plugins"]
    required = [p["id"] for p in plugins if not p.get("optional")]
    optional = [p["id"] for p in plugins if p.get("optional")]
    # record overrides relative to AI defaults
    overrides = {}
    for key in ("mode", "change_kind", "operator", "variant", "card_disposition", "tags", "pr_state", "origin_task", "execution_rhythm"):
        if fields[key] != defaults.get(key):
            overrides[key] = {"from": defaults.get(key), "to": fields[key]}
    if dropped:
        overrides["dropped_optional_plugins"] = {"from": [], "to": dropped}
    decisions = {
        "task": args.task,
        "status": "confirmed",
        "confirmed_at": now(),
        "user_reply": reply,
        "choices_file": str(choices_path),
        "selected": dict(fields, exclude_plugins=dropped),
        "ai_defaults": defaults,
        "overrides": overrides,
        "plugins": {
            "required": required,
            "optional": optional,
            "active": [p["id"] for p in plugins],
            "warnings": lock.get("warnings", []),
            "operator_pack": lock.get("operator_pack"),
        },
    }
    (intake_dir / "INTAKE_DECISIONS.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = render_decisions_md(decisions, reply)
    (intake_dir / "INTAKE_DECISIONS.md").write_text(md, encoding="utf-8")
    print("DECISIONS_FILE=%s" % (intake_dir / "INTAKE_DECISIONS.md"))
    print("DECISIONS_JSON=%s" % (intake_dir / "INTAKE_DECISIONS.json"))
    print("confirmed mode=%s%s operator=%s plugins=%s" % (
        fields["mode"], ("/"+fields["change_kind"]) if fields["change_kind"] else "",
        fields["operator"] or "-", ", ".join(p["id"] for p in plugins)))
    return 0


def render_decisions_md(d, reply):
    s = d["selected"]
    lines = [
        "# INTAKE_DECISIONS — %s" % d["task"],
        "",
        "> 用户门禁 0（Intake Selection Gate）记录。任务创建前必须由用户显式选择/确认 AI 默认项或修改项；未确认不得创建任务与推进。",
        "",
        "## 确认信息",
        "",
        "- status：`confirmed`",
        "- confirmed_at：%s" % d["confirmed_at"],
        "- 用户原始答复（原文）：",
        "",
        "```text",
        reply,
        "```",
        "",
        "## 最终选择",
        "",
        "| 项 | 值 |",
        "|---|---|",
        "| 模式 | `%s`%s |" % (s["mode"], (" / `%s`" % s["change_kind"]) if s["change_kind"] else ""),
        "| 算子 / 变体 | `%s` / `%s` |" % (s["operator"] or "—", s["variant"] or "—"),
        "| 卡片处置 | `%s` |" % s.get("card_disposition", "none"),
        "| 项目 / tags | %s |" % (", ".join("`%s`" % t for t in s["tags"]) or "—"),
        "| pr_state / origin_task | `%s` / `%s` |" % (s["pr_state"], s["origin_task"] or "—"),
        "| 执行节奏 | `%s` |" % s["execution_rhythm"],
        "| 必需插件 | %s |" % (", ".join("`%s`" % p for p in d["plugins"]["required"]) or "—"),
        "| 可选插件 | %s |" % (", ".join("`%s`" % p for p in d["plugins"]["optional"]) or "无"),
        "| 激活插件 | %s |" % (", ".join("`%s`" % p for p in d["plugins"]["active"]) or "—"),
        "| 取消的可选插件 | %s |" % (", ".join("`%s`" % p for p in s.get("exclude_plugins", [])) or "无"),
        "",
        "## 相对 AI 默认的修改",
        "",
    ]
    if d.get("overrides"):
        for k, v in d["overrides"].items():
            lines.append("- `%s`：%s → %s" % (k, json.dumps(v.get("from"), ensure_ascii=False), json.dumps(v.get("to"), ensure_ascii=False)))
    else:
        lines.append("- 无（全部采用 AI 默认）")
    lines += ["", "## 提示", ""]
    if d["plugins"].get("warnings"):
        lines += ["- %s" % w for w in d["plugins"]["warnings"]]
    else:
        lines.append("- 无")
    lines += ["", "> 该文件是任务创建的前置条件；`start_task.py`/`new_task.py --decisions` 必须引用本文件。"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="AIDevFlow intake selection gate")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("prepare")
    p.add_argument("--task", required=True)
    p.add_argument("--project", default=".aiwf/project.md")
    p.add_argument("--mode", required=True)
    p.add_argument("--change-kind", default="")
    p.add_argument("--operator", default="")
    p.add_argument("--tags", default="")
    p.add_argument("--pr-state", default="not_pushed")
    p.add_argument("--origin-task", default="")
    p.add_argument("--variant", default="")
    p.add_argument("--goal", default="")
    p.add_argument("--verify", default="")
    p.add_argument("--accept", default="")
    p.add_argument("--note", default="")
    p.add_argument("--workflow-root", default=None)

    c = sub.add_parser("confirm")
    c.add_argument("--task", required=True)
    c.add_argument("--project", default=".aiwf/project.md")
    c.add_argument("--reply", default="")
    c.add_argument("--reply-file", default="")
    c.add_argument("--from-choices", action="store_true")
    c.add_argument("--mode", default=None)
    c.add_argument("--change-kind", default=None)
    c.add_argument("--operator", default=None)
    c.add_argument("--tags", default=None)
    c.add_argument("--pr-state", default=None)
    c.add_argument("--origin-task", default=None)
    c.add_argument("--variant", default=None)
    c.add_argument("--card-disposition", default=None, choices=["research", "ready", "none"])
    c.add_argument("--goal", default=None)
    c.add_argument("--verify", default=None)
    c.add_argument("--accept", default=None)
    c.add_argument("--note", default=None)
    c.add_argument("--execution-rhythm", default=None)
    c.add_argument("--drop-plugin", action="append", default=[])
    c.add_argument("--workflow-root", default=None)

    args = ap.parse_args(argv)
    workflow_root = Path(args.workflow_root).resolve() if args.workflow_root else SCRIPTS.parent
    if args.cmd == "prepare":
        return write_choices(args, workflow_root)
    return confirm(args, workflow_root)


if __name__ == "__main__":
    sys.exit(main())
