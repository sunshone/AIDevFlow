#!/usr/bin/env bash
# AIDevFlow L1 test entry (includes mandatory intake selection gate checks).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
echo "== L1 checks (all)"
python3 "$ROOT/scripts/check.py" all
for s in check-core.sh check-plugins.sh check-skills.sh check-cards.sh check-artifacts.sh check-activation.sh; do
  bash "$ROOT/scripts/$s" >/dev/null
done
echo "PASS: individual check wrappers"
for f in "$ROOT"/scripts/*.sh "$ROOT"/plugins/*/scripts/*.sh; do bash -n "$f"; done
echo "PASS: shell syntax check"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "== install smoke (claude / opencode / generic)"
bash "$ROOT/scripts/install.sh" --target "$TMP/claude-proj" --harness claude >/dev/null
bash "$ROOT/scripts/install.sh" --target "$TMP/opencode-proj" --harness opencode >/dev/null
bash "$ROOT/scripts/install.sh" --target "$TMP/generic-proj" --harness generic >/dev/null
for f in \
  "$TMP/claude-proj/CLAUDE.md" \
  "$TMP/claude-proj/.claude/skills/using-ai-dev-flow/SKILL.md" \
  "$TMP/claude-proj/.claude/skills/talk-to-aidev/SKILL.md" \
  "$TMP/claude-proj/.claude/skills/configure-project/SKILL.md" \
  "$TMP/claude-proj/.claude/agents/aidev-flow/controller.md" \
  "$TMP/claude-proj/.aiwf/workflow/WORKFLOW.md" \
  "$TMP/claude-proj/.aiwf/workflow/scripts/intake_select.py" \
  "$TMP/claude-proj/.aiwf/workflow/scripts/start_task.py" \
  "$TMP/claude-proj/.aiwf/project.md" \
  "$TMP/opencode-proj/AGENTS.md" \
  "$TMP/opencode-proj/.opencode/skills/using-ai-dev-flow/SKILL.md" \
  "$TMP/generic-proj/AGENTS.md"; do
  [ -f "$f" ] || { echo "FAIL: install missing $f" >&2; exit 1; }
done
grep -q 'aidevflow:start' "$TMP/claude-proj/CLAUDE.md"
grep -q 'aidevflow:start' "$TMP/opencode-proj/AGENTS.md"
grep -q '^harness: claude' "$TMP/claude-proj/.aiwf/project.md"
grep -q '^harness: opencode' "$TMP/opencode-proj/.aiwf/project.md"
grep -q '^build_cmd: "bash .aiwf/workflow/scripts/command-stub.sh build_cmd"' "$TMP/claude-proj/.aiwf/project.md"
[ ! -e "$TMP/claude-proj/.aiwf/scripts" ]
grep -q '源码仓布局' "$TMP/claude-proj/.aiwf/project.md"
echo "PASS: install smoke"

echo "== init_project auto-detect + doctor smoke"
mkdir -p "$TMP/gfv-proj/repos/velox" "$TMP/gfv-proj/repos/velox4j" "$TMP/gfv-proj/repos/gluten" "$TMP/gfv-proj/repos/flink" "$TMP/gfv-proj/scripts"
for n in gfv_build gfv_format gfv_test gfv_e2e; do printf '#!/usr/bin/env bash\nexit 0\n' > "$TMP/gfv-proj/scripts/$n.sh"; done
bash "$ROOT/scripts/install.sh" --target "$TMP/gfv-proj" --harness opencode >/dev/null
grep -q '^project: gfv' "$TMP/gfv-proj/.aiwf/project.md"
grep -q '^harness: opencode' "$TMP/gfv-proj/.aiwf/project.md"
grep -q '^build_cmd: "bash scripts/gfv_build.sh"' "$TMP/gfv-proj/.aiwf/project.md"
grep -q '^e2e_cmd: "bash scripts/gfv_e2e.sh"' "$TMP/gfv-proj/.aiwf/project.md"
doctor_out=$(python3 "$TMP/gfv-proj/.aiwf/workflow/scripts/doctor.py" --target "$TMP/gfv-proj" 2>&1)
echo "$doctor_out" | grep -q 'DOCTOR OK'
# doctor warns on unfilled generic project (claude-proj before we write custom config)
doctor_warn=$(python3 "$TMP/claude-proj/.aiwf/workflow/scripts/doctor.py" --target "$TMP/claude-proj" 2>&1 || true)
echo "$doctor_warn" | grep -q 'WARN'
echo "== plugin script delegation smoke (GFV without project scripts)"
mkdir -p "$TMP/gfv-plugin-proj/repos/velox" "$TMP/gfv-plugin-proj/repos/velox4j" "$TMP/gfv-plugin-proj/repos/gluten" "$TMP/gfv-plugin-proj/repos/flink" "$TMP/gfv-plugin-proj/e2e/sql"
echo '-- smoke' > "$TMP/gfv-plugin-proj/e2e/sql/000_smoke.sql"
bash "$ROOT/scripts/install.sh" --target "$TMP/gfv-plugin-proj" --harness opencode >/dev/null
grep -q '^project: gfv' "$TMP/gfv-plugin-proj/.aiwf/project.md"
grep -q '^build_cmd: "bash .aiwf/workflow/plugins/gfv-build-unit-test/scripts/build.sh"' "$TMP/gfv-plugin-proj/.aiwf/project.md"
grep -q '^format_cmd: "bash .aiwf/workflow/plugins/gfv-build-unit-test/scripts/format.sh"' "$TMP/gfv-plugin-proj/.aiwf/project.md"
grep -q '^test_cmd: "bash .aiwf/workflow/plugins/gfv-build-unit-test/scripts/test.sh"' "$TMP/gfv-plugin-proj/.aiwf/project.md"
grep -q '^e2e_cmd: "bash .aiwf/workflow/plugins/gfv-e2e-dual-run/scripts/e2e.sh"' "$TMP/gfv-plugin-proj/.aiwf/project.md"
[ ! -e "$TMP/gfv-plugin-proj/.aiwf/scripts" ]
[ -f "$TMP/gfv-plugin-proj/.aiwf/workflow/plugins/gfv-build-unit-test/scripts/build.sh" ]
[ -f "$TMP/gfv-plugin-proj/.aiwf/workflow/plugins/gfv-e2e-dual-run/scripts/e2e.sh" ]
doctor_plugin=$(python3 "$TMP/gfv-plugin-proj/.aiwf/workflow/scripts/doctor.py" --target "$TMP/gfv-plugin-proj" 2>&1)
echo "$doctor_plugin" | grep -q 'DOCTOR OK: 0 warning(s)'
# missing script path must be caught by doctor (ERROR)
cp "$TMP/gfv-plugin-proj/.aiwf/project.md" "$TMP/gfv-plugin-proj/.aiwf/project.md.bak"
sed -i 's|gfv-build-unit-test/scripts/build.sh|gfv-build-unit-test/scripts/missing.sh|' "$TMP/gfv-plugin-proj/.aiwf/project.md"
if python3 "$TMP/gfv-plugin-proj/.aiwf/workflow/scripts/doctor.py" --target "$TMP/gfv-plugin-proj" >/tmp/doctor-missing.out 2>&1; then
  echo "FAIL: doctor should fail on missing command script" >&2; exit 1
fi
grep -q '指向的脚本不存在' /tmp/doctor-missing.out
mv "$TMP/gfv-plugin-proj/.aiwf/project.md.bak" "$TMP/gfv-plugin-proj/.aiwf/project.md"
echo "PASS: doctor missing-script detection"
echo "PASS: init_project/doctor smoke"
echo "PASS: plugin script delegation smoke"

echo "== intake selection gate + task/check smoke (installed target)"
cd "$TMP/claude-proj"
cat > .aiwf/project.md <<'EOF'
---
project: gfv
tags: []
harness: claude
base_branch: main
gate_mode: standard
knowledge_paths: [.aiwf/knowledge, knowledge]
build_cmd: "echo build"
format_cmd: "echo format"
test_cmd: "echo test"
e2e_cmd: ""
---
EOF

# 1) unconfirmed decisions must be rejected
cat > unconfirmed.json <<'EOF'
{"task": "t1", "status": "pending_user_selection", "user_reply": ""}
EOF
if python3 .aiwf/workflow/scripts/new_task.py --name t1 --decisions unconfirmed.json >/dev/null 2>&1; then
  echo "FAIL: unconfirmed intake should be rejected" >&2; exit 1
fi

# 2) prepare -> human reply -> confirm -> start task
python3 .aiwf/workflow/scripts/intake_select.py prepare \
  --task t1 --project .aiwf/project.md \
  --mode feature-modify --change-kind behavior-change \
  --operator rank --tags operator-development,stateful \
  --variant "ROW_NUMBER" --origin-task "tasks/rank-origin" \
  --goal "验证工作流骨架" --verify "脚本检查" \
  --accept "产物与插件解析正确" --note "示例" >/dev/null
[ -f .aiwf/intake/t1/INTAKE_CHOICES.md ]
grep -q 'pending_user_selection' .aiwf/intake/t1/INTAKE_CHOICES.md
grep -q 'personal-style' .aiwf/intake/t1/INTAKE_CHOICES.md
if python3 .aiwf/workflow/scripts/new_task.py --name t1 --decisions .aiwf/intake/t1/INTAKE_CHOICES.json >/dev/null 2>&1; then
  echo "FAIL: pending choices JSON must not be accepted as decisions" >&2; exit 1
fi
echo "使用默认" > .aiwf/intake/t1/USER_REPLY.txt
python3 .aiwf/workflow/scripts/intake_select.py confirm \
  --task t1 --project .aiwf/project.md --reply-file .aiwf/intake/t1/USER_REPLY.txt >/dev/null
grep -q '"status": "confirmed"' .aiwf/intake/t1/INTAKE_DECISIONS.json
grep -q '使用默认' .aiwf/intake/t1/INTAKE_DECISIONS.md
python3 .aiwf/workflow/scripts/start_task.py \
  --name t1 --decisions .aiwf/intake/t1/INTAKE_DECISIONS.json \
  --project .aiwf/project.md >/dev/null
grep -q 'mode-feature-modify' tasks/t1/PLUGINS.md
grep -q 'change-behavior-update' tasks/t1/PLUGINS.md
grep -q 'gfv-scope-guard' tasks/t1/PLUGINS.md
grep -q 'commit-history-guard' tasks/t1/PLUGINS.md
grep -q 'operator: `rank`' tasks/t1/PLUGINS.md
grep -q 'status: `draft`' tasks/t1/PLUGINS.md
grep -q '用户门禁 0' tasks/t1/USER_GATES.md
[ -f tasks/t1/INTAKE_DECISIONS.md ]
[ -f tasks/t1/INTAKE_DECISIONS.json ]
grep -q '变体：ROW_NUMBER' tasks/t1/PROMPT.md
grep -q '^variant: ROW_NUMBER$' tasks/t1/PROMPT.md
grep -q '"design": "light"' tasks/t1/plugins.lock.json
grep -q 'exclude_plugins' tasks/t1/PROMPT.md || true
python3 .aiwf/workflow/scripts/check.py artifacts --task tasks/t1 --stage intake >/dev/null
if python3 .aiwf/workflow/scripts/check.py artifacts --task tasks/t1 --stage spec >/dev/null 2>&1; then
  echo "FAIL: missing SPEC_REVIEW should fail artifact check" >&2; exit 1
fi
echo "PASS: task artifact existence/heading check + light stage_policy"

# 3) dropping a required plugin must be rejected
if python3 .aiwf/workflow/scripts/intake_select.py confirm \
  --task t1 --project .aiwf/project.md \
  --reply "改4=去掉 gfv-scope-guard；确认" \
  --drop-plugin gfv-scope-guard >/dev/null 2>&1; then
  echo "FAIL: dropping required plugin should be rejected" >&2; exit 1
fi

# 3b) choices-sheet reply column: blank must not fall back to AI defaults
python3 .aiwf/workflow/scripts/intake_select.py prepare \
  --task t3 --project .aiwf/project.md \
  --mode feature-modify --change-kind behavior-change \
  --operator rank --variant "ROW_NUMBER" --origin-task "tasks/rank-origin" \
  --goal "验证回复栏" --verify "脚本检查" \
  --accept "回复栏解析正确" --note "示例" >/dev/null
grep -q '^# aidevflow-reply$' .aiwf/intake/t3/INTAKE_CHOICES.md
grep -q '^reply: ""$' .aiwf/intake/t3/INTAKE_CHOICES.md
if python3 .aiwf/workflow/scripts/intake_select.py confirm \
  --task t3 --project .aiwf/project.md --from-choices >/dev/null 2>&1; then
  echo "FAIL: blank reply column must be rejected" >&2; exit 1
fi
[ ! -e .aiwf/intake/t3/INTAKE_DECISIONS.json ]
sed -i 's/^reply: ""$/reply: "我同意全部内容"/' .aiwf/intake/t3/INTAKE_CHOICES.md
if python3 .aiwf/workflow/scripts/intake_select.py confirm \
  --task t3 --project .aiwf/project.md --from-choices >/dev/null 2>&1; then
  echo "FAIL: unreadable reply column must be rejected" >&2; exit 1
fi
[ ! -e .aiwf/intake/t3/INTAKE_DECISIONS.json ]
sed -i 's/^reply: .*$/reply: "改 6=confirm_each_stage；改 4=去掉 personal-style；确认"/' .aiwf/intake/t3/INTAKE_CHOICES.md
python3 .aiwf/workflow/scripts/intake_select.py confirm \
  --task t3 --project .aiwf/project.md --from-choices >/dev/null
grep -q '"execution_rhythm": "confirm_each_stage"' .aiwf/intake/t3/INTAKE_DECISIONS.json
grep -q '改 6=confirm_each_stage' .aiwf/intake/t3/INTAKE_DECISIONS.md
if python3 -c "import json,sys;d=json.load(open('.aiwf/intake/t3/INTAKE_DECISIONS.json'));sys.exit(0 if 'personal-style' in d['plugins']['active'] else 1)"; then
  echo "FAIL: dropped optional plugin must not be active via reply column" >&2; exit 1
fi
[ "$(python3 -c "import json;print(json.load(open('.aiwf/intake/t3/INTAKE_DECISIONS.json'))['selected']['exclude_plugins'])")" = "['personal-style']" ]
sed -i 's/^reply: .*$/reply: "取消"/' .aiwf/intake/t3/INTAKE_CHOICES.md
rc=0
python3 .aiwf/workflow/scripts/intake_select.py confirm \
  --task t3 --project .aiwf/project.md --from-choices >/dev/null || rc=$?
[ "$rc" -eq 3 ]
echo "PASS: choices-sheet reply column (blank rejected, parsed, cancel)"

# 4) dropping an optional plugin is allowed and recorded
python3 .aiwf/workflow/scripts/intake_select.py prepare \
  --task t2 --project .aiwf/project.md \
  --mode feature-new --operator rank \
  --variant "ROW_NUMBER" \
  --goal "验证可选插件取消与 tags 自动推导" --verify "脚本检查" --accept "personal-style 被取消" --note "示例" >/dev/null
grep -q 'operator-development' .aiwf/intake/t2/INTAKE_CHOICES.md
grep -q 'stateful' .aiwf/intake/t2/INTAKE_CHOICES.md
python3 .aiwf/workflow/scripts/intake_select.py confirm \
  --task t2 --project .aiwf/project.md \
  --reply "改4=去掉 personal-style；确认" \
  --drop-plugin personal-style >/dev/null
python3 .aiwf/workflow/scripts/start_task.py \
  --name t2 --decisions .aiwf/intake/t2/INTAKE_DECISIONS.json \
  --project .aiwf/project.md >/dev/null
if grep -q '`personal-style`' tasks/t2/PLUGINS.md; then
  echo "FAIL: dropped optional plugin should not be active" >&2; exit 1
fi
grep -q 'exclude_plugins: \[personal-style\]' tasks/t2/PROMPT.md
grep -q 'gfv-scope-guard' tasks/t2/PLUGINS.md
grep -q 'gfv-stateful-contract' tasks/t2/PLUGINS.md
if bash .aiwf/workflow/scripts/run-checks.sh --task tasks/t2 --stage design >/dev/null 2>&1; then
  echo "FAIL: draft operator card must block spec/design gate via script check" >&2; exit 1
fi
grep -q 'FAIL' tasks/t2/plugins/CHECK_SUMMARY-design.md
echo "PASS: card-verified script blocker"

# 5) task-brief + run-checks (baseline blocker fails then passes)
bash .aiwf/workflow/scripts/task-brief.sh tasks/t1 implement >/dev/null
grep -q 'gfv-scope-guard' tasks/t1/briefs/implement.md
if bash .aiwf/workflow/scripts/run-checks.sh --task tasks/t1 --stage implement >/dev/null 2>&1; then
  echo "FAIL: expected baseline blocker check to fail on fresh task" >&2; exit 1
fi
python3 - <<'PY'
from pathlib import Path
Path('tasks/t1/BASELINE.md').write_text('''# BASELINE — t1

- origin_task / PR：tasks/rank-origin
- 仓库/分支：repo / feat/t1
- 基线 commit（完整 SHA）：0123456789abcdef0123456789abcdef01234567
- pr_state：not_pushed

## 当前行为

当前实现行为与测试覆盖记录已填写，用于通过基线脚本检查。
''', encoding='utf-8')
Path('tasks/t1/IMPACT_ANALYSIS.md').write_text('# IMPACT_ANALYSIS — t1\n\n' + '影响面记录：受影响文件、接口、测试与文档。' * 6 + '\n', encoding='utf-8')
PY
bash .aiwf/workflow/scripts/run-checks.sh tasks/t1 implement >/dev/null
grep -q 'PASS' tasks/t1/plugins/CHECK_SUMMARY-implement.md
grep -q 'PENDING (reviewer)' tasks/t1/plugins/CHECK_SUMMARY-implement.md
echo "PASS: intake selection gate + task/resolver/check smoke"

echo "== review-package smoke"
mkdir -p "$TMP/gitrepo/tasks/t"
cd "$TMP/gitrepo"
git init -q
git config user.email test@example.com
git config user.name test
echo a > a.txt
git add a.txt
git commit -qm init
echo b >> a.txt
git commit -qam second
out=$(bash "$ROOT/scripts/review-package.sh" "$TMP/gitrepo/tasks/t" HEAD~1 HEAD)
[ -f "$out" ] && grep -q '## Diff' "$out"
echo "PASS: review-package smoke"

echo "== uninstall smoke"
mkdir -p "$TMP/uninstall-proj/tasks/dummy" "$TMP/uninstall-proj/.aiwf/knowledge/operators/demo"
echo "user content" > "$TMP/uninstall-proj/AGENTS.md"
echo "task note" > "$TMP/uninstall-proj/tasks/dummy/NOTE.md"
echo "card" > "$TMP/uninstall-proj/.aiwf/knowledge/operators/demo/card.md"
bash "$ROOT/scripts/install.sh" --target "$TMP/uninstall-proj" --harness opencode >/dev/null
grep -q 'aidevflow:start' "$TMP/uninstall-proj/AGENTS.md"
bash "$ROOT/scripts/uninstall.sh" --target "$TMP/uninstall-proj" >/dev/null
[ ! -e "$TMP/uninstall-proj/.aiwf/workflow" ]
[ ! -e "$TMP/uninstall-proj/.opencode/skills/using-ai-dev-flow" ]
[ ! -e "$TMP/uninstall-proj/.opencode/agents/aidev-flow" ]
! grep -q 'aidevflow:start' "$TMP/uninstall-proj/AGENTS.md"
grep -q '^user content' "$TMP/uninstall-proj/AGENTS.md"
[ -f "$TMP/uninstall-proj/tasks/dummy/NOTE.md" ]
[ ! -e "$TMP/uninstall-proj/.aiwf" ]
bash "$ROOT/scripts/uninstall.sh" --target "$TMP/uninstall-proj" >/dev/null

mkdir -p "$TMP/keep-proj/tasks/dummy" "$TMP/keep-proj/.aiwf/knowledge/operators/demo"
echo "task note" > "$TMP/keep-proj/tasks/dummy/NOTE.md"
echo "card" > "$TMP/keep-proj/.aiwf/knowledge/operators/demo/card.md"
bash "$ROOT/scripts/install.sh" --target "$TMP/keep-proj" --harness opencode >/dev/null
bash "$ROOT/scripts/uninstall.sh" --target "$TMP/keep-proj" --keep-data >/dev/null
[ ! -e "$TMP/keep-proj/.aiwf/workflow" ]
[ ! -e "$TMP/keep-proj/.opencode/skills/using-ai-dev-flow" ]
[ -f "$TMP/keep-proj/.aiwf/project.md" ]
[ -f "$TMP/keep-proj/.aiwf/knowledge/operators/demo/card.md" ]
[ -f "$TMP/keep-proj/tasks/dummy/NOTE.md" ]

mkdir -p "$TMP/purge-proj"
bash "$ROOT/scripts/install.sh" --target "$TMP/purge-proj" --harness claude >/dev/null
[ -f "$TMP/purge-proj/CLAUDE.md" ]
bash "$ROOT/scripts/uninstall.sh" --target "$TMP/purge-proj" --harness claude --purge >/dev/null
[ ! -e "$TMP/purge-proj/.aiwf" ]
[ ! -e "$TMP/purge-proj/CLAUDE.md" ]
[ ! -e "$TMP/purge-proj/.claude/skills/using-ai-dev-flow" ]

mkdir -p "$TMP/dry-proj"
bash "$ROOT/scripts/install.sh" --target "$TMP/dry-proj" --harness generic >/dev/null
bash "$ROOT/scripts/uninstall.sh" --target "$TMP/dry-proj" --dry-run >/dev/null
[ -e "$TMP/dry-proj/.aiwf/workflow" ]
[ -f "$TMP/dry-proj/AGENTS.md" ]
echo "PASS: uninstall smoke"

echo "ALL AIDevFlow TESTS PASSED"
