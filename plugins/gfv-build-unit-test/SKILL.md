---
name: gfv-build-unit-test
description: GFV 构建/格式/单测能力：命令取自项目配置，长输出归档 tmp 日志；不手写绕过构建入口
---

# 构建 / 格式 / 单测

## 约定

- 命令来源优先级：`.aiwf/project.md` 的 `build_cmd` / `format_cmd` / `test_cmd` > 项目既有脚本；不手写绕过构建入口。
- 每次提交前：构建通过 + 格式检查通过（日志入 `tmp/<task>/logs/cmd-outputs/`）+ 相关单测通过；任一不过不得 commit。
- 单测按改动面选择目标套件并保证全绿；失败日志完整归档并写入 IMPLEMENTATION/VERIFY。
- 命令输出重定向到 `tmp/<task>/logs/cmd-outputs/<name>.log`，报告引用日志路径。
- 能力知识/候选命令依据见 `references/command-candidates.md`；AI 在 `configure-project` 阶段可据此起草项目命令候选，经用户确认后直接写入 `.aiwf/project.md` 的四个字段（可指向项目 `scripts/` 脚本）。插件承载领域能力与默认脚本，项目负责在 `project.md` 选择/覆盖具体命令。
- 插件自带 GFV 可执行脚本（自包含、不依赖其他工作流项目）：
  - `scripts/build.sh`：优先项目 `scripts/gfv_build.sh`；否则对 `repos/velox4j`、`repos/gluten/gluten-flink` 执行 Maven 构建（完整 C++/jar 部署由项目脚本覆盖）。
  - `scripts/format.sh`：优先项目 `scripts/gfv_format.sh`；否则按仓执行 clang-format（velox/gluten C++ 改动文件）与 Maven spotless（velox4j、gluten-flink planner/ut）。
  - `scripts/test.sh`：优先项目 `scripts/gfv_test.sh`；可选 `AIWF_VELOX_TEST_TARGET`（在 `AIWF_VELOX_BUILD_DIR` 或 `repos/velox/build` 用 ctest 执行 C++ 目标）、velox4j `mvn test`、gluten-flink `mvn test -pl ut -am`。
  - GFV 项目安装时 `init_project.py` 把 `.aiwf/project.md` 的 `build_cmd/format_cmd/test_cmd` 直接指向插件脚本；项目可在 project.md 改为自己的 `scripts/gfv_*.sh` 覆盖。
