# GFV 构建/格式/单测命令说明（gfv-build-unit-test 插件）

> 插件自带自包含脚本 `scripts/{build,format,test}.sh`（由 GFV 项目 `.aiwf/project.md` 直接指向）。若项目有专门构建/测试流水线，可在用户确认后把 `.aiwf/project.md` 对应命令改为项目 `scripts/` 下脚本；插件脚本优先调用项目 `scripts/gfv_{build,format,test}.sh`（若存在）。

## build（scripts/build.sh）

| 行为 | 说明 |
|---|---|
| 项目覆盖 | 若存在 `scripts/gfv_build.sh|gfv-build.sh` 直接执行（推荐用于完整 C++ 构建、jar 部署到 Flink 等流程） |
| 默认实现 | 对 `repos/velox4j` 执行 `mvn -q -DskipTests install`；对 `repos/gluten/gluten-flink` 执行 `mvn -q -DskipTests install`；均不存在则报错 |
| 注意 | 默认 Maven 构建不保证替代完整 C++ 原生构建/Flink 部署；需要时由项目脚本覆盖 |

## format（scripts/format.sh）

| 行为 | 说明 |
|---|---|
| 项目覆盖 | 若存在 `scripts/gfv_format.sh|gfv-format.sh` 直接执行 |
| 默认实现 | 支持 `check|fix [repo...]`（默认检查存在的 `repos/velox`、`repos/velox4j`、`repos/gluten`）：velox/gluten 的 git 改动 C/C++ 文件用 clang-format `--dry-run --Werror`（fix 用 `-i`）；velox4j 用 `mvn -q spotless:check|apply`；gluten-flink 用 `mvn -q spotless:check|apply -pl planner,ut` |
| 依赖 | clang-format、mvn；缺失需在项目脚本中提供可用工具链 |

## test（scripts/test.sh）

| 行为 | 说明 |
|---|---|
| 项目覆盖 | 若存在 `scripts/gfv_test.sh|gfv-test.sh` 直接执行 |
| C++ 单测 | 通过位置参数或 `AIWF_VELOX_TEST_TARGET` 指定目标；在 `AIWF_VELOX_BUILD_DIR`（默认 `repos/velox/build`）用 `ctest -R <target> --output-on-failure`；未指定目标时 WARN 说明 C++ 未执行 |
| Java 单测 | `repos/velox4j` 跑 `mvn -q test`；`repos/gluten/gluten-flink` 跑 `mvn -q test -pl ut -am`；日志落 `tmp/aiwf-plugin-tests/` |
| 注意 | 具体测试目标与已知环境问题由项目脚本/测试命令决定；不在本插件内假设其他项目的脚本 |
