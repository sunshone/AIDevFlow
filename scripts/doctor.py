#!/usr/bin/env python3
"""Check AIDevFlow installation and project config readiness for new users."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from init_project import parse_frontmatter, is_stub_command, command_script_path  # noqa: E402

errors = []
warnings = []


def err(msg):
    errors.append(msg)
    print("ERROR: %s" % msg)


def warn(msg):
    warnings.append(msg)
    print("WARN: %s" % msg)


def info(msg):
    print("OK: %s" % msg)



def main(argv=None):
    ap = argparse.ArgumentParser(description="AIDevFlow doctor")
    ap.add_argument("--target", default=".")
    ap.add_argument("--harness", default=None, choices=["claude", "opencode", "codex", "generic"])
    args = ap.parse_args(argv)
    t = Path(args.target).resolve()
    if not t.is_dir():
        print("ERROR: target not found: %s" % t, file=sys.stderr)
        return 2
    wf = t / ".aiwf" / "workflow"
    pm = t / ".aiwf" / "project.md"
    if not (wf / "WORKFLOW.md").is_file():
        err("workflow not installed: %s (run scripts/install.sh)" % wf)
    else:
        info("workflow installed: %s" % wf)
    if not pm.is_file():
        err("project config missing: %s (run install.sh or scripts/init_project.py --write)" % pm)
    else:
        meta, _ = parse_frontmatter(pm.read_text(encoding="utf-8"))
        proj = meta.get("project", "generic") or "generic"
        harness = meta.get("harness", "generic") or "generic"
        info("project config: project=%s harness=%s" % (proj, harness))
        if proj == "generic":
            warn("project 仍是 generic；GFV 等领域的插件不会激活；请用 init_project.py --write 自动探测或填写 project")
        if harness == "generic":
            warn("harness 仍是 generic；请填写实际 harness（opencode/claude/codex/generic）")
        empty = []
        missing_scripts = []
        for k in ("build_cmd", "format_cmd", "test_cmd", "e2e_cmd"):
            v = (meta.get(k) or "").strip()
            if not v or is_stub_command(t, v):
                empty.append(k)
                continue
            sp = command_script_path(t, v)
            if sp is not None:
                if not sp.is_file():
                    missing_scripts.append((k, str(sp)))
                else:
                    try:
                        if "AIDEVFLOW_STUB" in sp.read_text(encoding="utf-8", errors="ignore"):
                            empty.append(k)
                    except Exception:
                        pass
        for k, sp in missing_scripts:
            err("命令 %s 指向的脚本不存在或不可读：%s" % (k, sp))
        if empty:
            warn("命令尚未配置（仍为 stub/空）：%s；这是安装后的预期状态——在 opencode/claude 会话中对 AI 说“帮我检查项目并自动配置构建/测试命令”，或直接发起任务；AI 会按 configure-project 技能给候选并经你确认后写入 .aiwf/project.md（或接入插件脚本），告警即消除" % ", ".join(empty))
            info("当前 implement/verify 暂不能自动执行；AI 配置完成前请勿把 stub 当作已配置。高级用户可手工编辑 %s 或建 scripts/gfv_*.sh 后重跑 init_project.py --write" % pm)
        elif not missing_scripts:
            info("project commands configured")
        # GFV runtime prerequisites (commands wired but environment may be missing)
        if proj == "gfv":
            repos_dir = t / "repos"
            if not repos_dir.is_dir():
                warn("GFV 运行前置未就绪：未找到 repos/{velox,velox4j,gluten,flink}")
            else:
                missing_repos = [r for r in ("velox", "velox4j", "gluten", "flink") if not (repos_dir / r).is_dir()]
                if missing_repos:
                    warn("GFV 源码仓缺失：repos/%s；build/e2e 可能失败" % ", ".join(missing_repos))
    # entry / harness files
    candidates = []
    if args.harness in (None, "claude"):
        if (t / ".claude").is_dir() or (t / "CLAUDE.md").is_file():
            candidates.append(("claude", t / "CLAUDE.md"))
    if args.harness in (None, "opencode"):
        if (t / ".opencode").is_dir() or (t / "AGENTS.md").is_file():
            candidates.append(("opencode", t / "AGENTS.md"))
    if args.harness in (None, "codex"):
        if (t / ".agents").is_dir():
            candidates.append(("codex", t / "AGENTS.md"))
    if args.harness == "generic" or not candidates:
        candidates.append(("generic", t / "AGENTS.md"))
    for name, entry in candidates:
        if entry.is_file() and "<!-- aidevflow:start -->" in entry.read_text(encoding="utf-8"):
            info("entry block present: %s (%s)" % (entry, name))
        else:
            warn("entry block not found in %s (%s)" % (entry, name))
        if name == "claude":
            ok = (t / ".claude/skills/using-ai-dev-flow/SKILL.md").is_file()
        elif name == "opencode":
            ok = (t / ".opencode/skills/using-ai-dev-flow/SKILL.md").is_file()
        elif name == "codex":
            ok = (t / ".agents/skills/using-ai-dev-flow/SKILL.md").is_file()
        else:
            ok = True
        if ok:
            info("core skills present (%s)" % name)
        else:
            warn("core skills missing for %s" % name)
    if errors:
        print("DOCTOR FAILED: %d error(s), %d warning(s)" % (len(errors), len(warnings)))
        return 1
    print("DOCTOR OK: %d warning(s)" % len(warnings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
