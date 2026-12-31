#!/usr/bin/env bash
# AIDevFlow core stub command helper for projects without configured build/format/test/e2e commands.
# Usage (written into .aiwf/project.md): bash .aiwf/workflow/scripts/command-stub.sh <key>
set -euo pipefail
key="${1:-command}"
echo "ERROR: ${key} 未配置（AIDevFlow stub）。请在 .aiwf/project.md 改为项目真实命令或项目脚本；GFV 项目应直接使用 gfv-build-unit-test / gfv-e2e-dual-run 插件脚本。" >&2
exit 1
