# Change journal (tiny-trellis)

## 2026-11-19 17:42
- Reason: Mark the TypeScript-era specs in the knowledge index and rewrite the AGENTS.md leftover section after migrating this repository to tiny-trellis
- Changed: .trellis/spec/index.md, AGENTS.md
- Verify: none — docs-only change to AGENTS.md and the knowledge index
- Checks: no project checks registered
- Review: self
- Commit: f774619

## 2026-11-19 17:49
- Reason: Delete the leftover .zcode/ ZCode setup, whose hooks no longer worked after the migration, and describe the remaining TypeScript-era leftovers accurately in AGENTS.md
- Changed: .zcode/agents/trellis-check.md, .zcode/agents/trellis-implement.md, .zcode/agents/trellis-research.md, .zcode/commands/trellis/continue.md, .zcode/commands/trellis/finish-work.md, .zcode/config.json, .zcode/hooks/inject-shell-session-context.py, .zcode/hooks/inject-subagent-context.py, .zcode/hooks/inject-workflow-state.py, .zcode/hooks/session-start.py, AGENTS.md
- Verify: `test ! -e .zcode && test -z "$(git ls-files .zcode)"` — exit 0 — no output
- Checks: no project checks registered
- Review: independent
- Commit: 8396c3c (with uncommitted changes)

## 2026-11-23 16:17
- Reason: 技能名向上游操作习惯靠拢：tt-clarify 改名 tt-brainstorm，tt-task 拆出 tt-continue，新增仅用户调用的 tt-grillme
- Changed: AGENTS.md, README.md, docs/design.md, docs/zh/agents-block.zh.md, docs/zh/skills.zh.md, tests/test_skills.py, ttlib/assets/agents-block.md, ttlib/assets/skills/tt-brainstorm/SKILL.md, ttlib/assets/skills/tt-clarify/SKILL.md, ttlib/assets/skills/tt-continue/SKILL.md, ttlib/assets/skills/tt-grillme/SKILL.md, ttlib/assets/skills/tt-task/SKILL.md, ttlib/skills.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Commit: 6f91f00 (with uncommitted changes)

## 2026-11-23 16:42
- Reason: init 移走不再安装的文件后会留下空目录，现在一并删除到项目根为止
- Changed: README.md, tests/test_upgrade.py, ttlib/ownership.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: self
- Commit: b85d8b9 (with uncommitted changes)

## 2026-11-23 17:08
- Reason: 延续上游 trellis update 的操作习惯，增加只用于已安装项目的 tt update 别名
- Changed: README.md, docs/design.md, tests/test_migrate.py, tests/test_upgrade.py, ttlib/cli.py, ttlib/install.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Commit: 4d03d1d (with uncommitted changes)

## 2026-11-24 11:54
- Reason: 从项目副本运行 init/update 会把整个 ttlib 当作不再使用而移走；改为原样保留副本的 manifest 记录，并把修复装进本仓库副本
- Changed: .trellis/tiny/manifest.json, .trellis/tiny/ttlib/install.py, docs/design.md, tests/test_upgrade.py, ttlib/install.py
- Verify: `python -m unittest discover -s tests && python3 .trellis/tiny/tt.py update --dry-run` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Commit: dcbab6d (with uncommitted changes)

## 2026-12-02 14:37
- Reason: 实现双层平台架构（generic/claude/codex/antigravity）、自包含全局安装与用户级 PATH 配置、新手交互式 init 与跨机 .runtime 自愈、中英双语终端看板，并记录规范至 .trellis/spec/platforms-and-ux.md 与 .trellis/spec/index.md
- Changed: .trellis/spec/index.md, .trellis/spec/platforms-and-ux.md, .trellis/tasks/2026-12-01-platform-install-and-status-ux-upgrade.md, README.md, docs/design.md, docs/zh/agents-block.zh.md, docs/zh/skills.zh.md, tests/support.py, tests/test_launcher.py, tests/test_migrate.py, tests/test_ux_and_platforms.py, tests/test_workflow.py, ttlib/assets/agents-block.md, ttlib/assets/skills/tt-record/SKILL.md, ttlib/assets/skills/tt-review/SKILL.md, ttlib/cli.py, ttlib/hookconfig.py, ttlib/i18n.py, ttlib/install.py, ttlib/journal.py, ttlib/launcher.py, ttlib/project.py, ttlib/skills.py, ttlib/snapshot.py, ttlib/state.py, ttlib/tasks.py, ttlib/turn.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Commit: c1d18b9 (with uncommitted changes)

## 2026-12-02 15:22
- Reason: 统一仓库内项目命名为 tiny-trellis (tt)，更新 AGENTS.md、docs/design.md 与 README.md 标题
- Changed: AGENTS.md, README.md, docs/design.md
- Verify: none — docs-only naming update
- Checks: no project checks registered
- Review: self
- Commit: 25e35b8 (with uncommitted changes)

## 2026-12-03 10:49
- Reason: 修复 Antigravity SessionStart hook 因 systemMessage.metadata 触发 ScrubInternalFields panic 导致整条注入被丢弃的问题，加固空 cwd 回退到 workspacePaths，同步本仓库安装副本与文档，并记录规则至 .trellis/spec/platforms-and-ux.md 与 .trellis/spec/research/antigravity-session-start-metadata.md
- Changed: .trellis/spec/platforms-and-ux.md, .trellis/spec/research/antigravity-session-start-metadata.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/cli.py, .trellis/tiny/ttlib/install.py, .trellis/tiny/ttlib/turn.py, docs/design.md, tests/test_ux_and_platforms.py, ttlib/cli.py, ttlib/install.py, ttlib/turn.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: self
- Commit: 458a8cc (with uncommitted changes)

## 2026-12-03 12:01
- Reason: 新增模型与用户均可调用的 tt-finish 技能以统一承载小任务收尾与跨会话任务关闭/放弃流程，调整 tt-continue/tt-task/tt-review/受管块分工，修复多活跃任务关闭后 finish 误归属问题，并同步中文对照、设计文档、README、测试与本仓库安装副本
- Changed: .agents/skills/tt-continue/SKILL.md, .agents/skills/tt-finish/SKILL.md, .agents/skills/tt-review/SKILL.md, .agents/skills/tt-task/SKILL.md, .claude/skills/tt-continue/SKILL.md, .claude/skills/tt-finish/SKILL.md, .claude/skills/tt-review/SKILL.md, .claude/skills/tt-task/SKILL.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/assets/agents-block.md, .trellis/tiny/ttlib/assets/skills/tt-continue/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-finish/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-review/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-task/SKILL.md, .trellis/tiny/ttlib/cli.py, .trellis/tiny/ttlib/finish.py, .trellis/tiny/ttlib/tasks.py, AGENTS.md, README.md, docs/design.md, docs/zh/agents-block.zh.md, docs/zh/skills.zh.md, tests/test_skills.py, tests/test_workflow.py, ttlib/assets/agents-block.md, ttlib/assets/skills/tt-continue/SKILL.md, ttlib/assets/skills/tt-finish/SKILL.md, ttlib/assets/skills/tt-review/SKILL.md, ttlib/assets/skills/tt-task/SKILL.md, ttlib/cli.py, ttlib/finish.py, ttlib/tasks.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Commit: 458a8cc (with uncommitted changes)

## 2026-12-03 15:34
- Reason: 新增仅用户调用的只读技能 tt-status，在会话内汇总 status、活跃任务 task list 与 log -n 3 看板，并同步受管块、中文对照、设计文档、README、测试与本仓库安装副本
- Changed: .agents/skills/tt-status/SKILL.md, .agents/skills/tt-status/agents/openai.yaml, .claude/skills/tt-status/SKILL.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/assets/agents-block.md, .trellis/tiny/ttlib/assets/skills/tt-status/SKILL.md, .trellis/tiny/ttlib/skills.py, AGENTS.md, README.md, docs/design.md, docs/zh/agents-block.zh.md, docs/zh/skills.zh.md, tests/test_skills.py, ttlib/assets/agents-block.md, ttlib/assets/skills/tt-status/SKILL.md, ttlib/skills.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Commit: 458a8cc (with uncommitted changes)

## 2026-12-03 17:47
- Reason: Document deploying tt to a new machine and project, and add a Chinese README
- Changed: AGENTS.md, README.md, README.zh.md
- Verify: `python -m unittest discover -s tests` — exit 0 — OK
- Checks: no project checks registered
- Review: self
- Commit: 699f691 (with uncommitted changes)

## 2026-12-08 15:16
- Reason: Reorganize repository into src/ + bin/ layout, remove TypeScript/upstream Trellis legacy files, record layout rules in .trellis/spec/repo-layout.md and .trellis/spec/index.md, update docs and tests, and sync self-hosted .trellis/tiny/ copy
- Changed: .codex/config.toml, .gitattributes, .github/workflows/test.yml, .gitignore, .trellis/.gitignore, .trellis/archive/upstream-20261119-173834/.gitignore, .trellis/archive/upstream-20261119-173834/.trellis/.template-hashes.json, .trellis/archive/upstream-20261119-173834/.trellis/.version, .trellis/archive/upstream-20261119-173834/.trellis/config.yaml, .trellis/archive/upstream-20261119-173834/.trellis/scripts/__init__.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/add_session.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/__init__.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/active_task.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/cli_adapter.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/config.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/developer.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/git.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/git_context.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/io.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/log.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/packages_context.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/paths.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/safe_commit.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/session_context.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/task_context.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/task_queue.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/task_store.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/task_utils.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/tasks.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/trellis_config.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/types.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/common/workflow_phase.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/get_context.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/get_developer.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/init_developer.py, .trellis/archive/upstream-20261119-173834/.trellis/scripts/task.py, .trellis/archive/upstream-20261119-173834/.trellis/workflow.md, .trellis/archive/upstream-20261119-173834/MIGRATION.md, .trellis/spec/backend/database-guidelines.md, .trellis/spec/backend/directory-structure.md, .trellis/spec/backend/error-handling.md, .trellis/spec/backend/index.md, .trellis/spec/backend/logging-guidelines.md, .trellis/spec/backend/quality-guidelines.md, .trellis/spec/backend/tiny-package-contracts.md, .trellis/spec/frontend/component-guidelines.md, .trellis/spec/frontend/directory-structure.md, .trellis/spec/frontend/hook-guidelines.md, .trellis/spec/frontend/index.md, .trellis/spec/frontend/quality-guidelines.md, .trellis/spec/frontend/state-management.md, .trellis/spec/frontend/type-safety.md, .trellis/spec/guides/code-reuse-thinking-guide.md, .trellis/spec/guides/cross-layer-thinking-guide.md, .trellis/spec/guides/cross-platform-thinking-guide.md, .trellis/spec/guides/index.md, .trellis/spec/index.md, .trellis/spec/repo-layout.md, .trellis/spec/upstream-tasks.md, .trellis/tasks/00-bootstrap-guidelines/prd.md, .trellis/tasks/00-bootstrap-guidelines/task.json, .trellis/tasks/2026-12-08-reorganize-repository-layout-and-clean-legacy-files.md, .trellis/tasks/archive/2026-09/09-14-trellis-tiny/check.jsonl, .trellis/tasks/archive/2026-09/09-14-trellis-tiny/design.md, .trellis/tasks/archive/2026-09/09-14-trellis-tiny/implement.jsonl, .trellis/tasks/archive/2026-09/09-14-trellis-tiny/implement.md, .trellis/tasks/archive/2026-09/09-14-trellis-tiny/prd.md, .trellis/tasks/archive/2026-09/09-14-trellis-tiny/research/skill-roots-and-channel-footprint.md, .trellis/tasks/archive/2026-09/09-14-trellis-tiny/task.json, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/launcher.py, .trellis/workspace/index.md, .trellis/workspace/rollbin/index.md, .trellis/workspace/rollbin/journal-1.md, AGENTS.md, README.md, README.zh.md, bin/tt, bin/tt.cmd, docs/design.md, docs/zh/agents-block.zh.md, docs/zh/reviewer.zh.md, docs/zh/skills.zh.md, src/tt.py, src/ttlib/__init__.py, src/ttlib/assets/agents-block.md, src/ttlib/assets/reviewer.md, src/ttlib/assets/reviewer.toml, src/ttlib/assets/skills/tt-bootstrap/SKILL.md, src/ttlib/assets/skills/tt-brainstorm/SKILL.md, src/ttlib/assets/skills/tt-continue/SKILL.md, src/ttlib/assets/skills/tt-digest/SKILL.md, src/ttlib/assets/skills/tt-finish/SKILL.md, src/ttlib/assets/skills/tt-grillme/SKILL.md, src/ttlib/assets/skills/tt-record/SKILL.md, src/ttlib/assets/skills/tt-review/SKILL.md, src/ttlib/assets/skills/tt-status/SKILL.md, src/ttlib/assets/skills/tt-task/SKILL.md, src/ttlib/assets/spec-index.md, src/ttlib/assets/task.md, src/ttlib/assets/tt.py, src/ttlib/checks.py, src/ttlib/cli.py, src/ttlib/environment.py, src/ttlib/errors.py, src/ttlib/files.py, src/ttlib/finish.py, src/ttlib/hookconfig.py, src/ttlib/i18n.py, src/ttlib/install.py, src/ttlib/journal.py, src/ttlib/launcher.py, src/ttlib/managed.py, src/ttlib/migrate.py, src/ttlib/ownership.py, src/ttlib/project.py, src/ttlib/skills.py, src/ttlib/snapshot.py, src/ttlib/state.py, src/ttlib/tasks.py, src/ttlib/turn.py, src/ttlib/upstream.py, tests/support.py, tests/test_init.py, tests/test_launcher.py, tests/test_skills.py, tests/test_upgrade.py, tests/test_ux_and_platforms.py, tt, tt.cmd, tt.py, ttlib/__init__.py, ttlib/assets/agents-block.md, ttlib/assets/reviewer.md, ttlib/assets/reviewer.toml, ttlib/assets/skills/tt-bootstrap/SKILL.md, ttlib/assets/skills/tt-brainstorm/SKILL.md, ttlib/assets/skills/tt-continue/SKILL.md, ttlib/assets/skills/tt-digest/SKILL.md, ttlib/assets/skills/tt-finish/SKILL.md, ttlib/assets/skills/tt-grillme/SKILL.md, ttlib/assets/skills/tt-record/SKILL.md, ttlib/assets/skills/tt-review/SKILL.md, ttlib/assets/skills/tt-status/SKILL.md, ttlib/assets/skills/tt-task/SKILL.md, ttlib/assets/spec-index.md, ttlib/assets/task.md, ttlib/assets/tt.py, ttlib/checks.py, ttlib/cli.py, ttlib/environment.py, ttlib/errors.py, ttlib/files.py, ttlib/finish.py, ttlib/hookconfig.py, ttlib/i18n.py, ttlib/install.py, ttlib/journal.py, ttlib/launcher.py, ttlib/managed.py, ttlib/migrate.py, ttlib/ownership.py, ttlib/project.py, ttlib/skills.py, ttlib/snapshot.py, ttlib/state.py, ttlib/tasks.py, ttlib/turn.py, ttlib/upstream.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK (skipped=1)
- Checks: no project checks registered
- Review: independent
- Task: .trellis/tasks/2026-12-08-reorganize-repository-layout-and-clean-legacy-files.md
- Commit: 699f691 (with uncommitted changes)

## 2026-12-09 16:30
- Reason: Add native DeepSeek Harness (dsh >= 0.2.2-rc.5) platform support and zero-dependency Cordis plugin bundle (@tiny-trellis/dsh-plugin)
- Changed: .agents/skills/tt-review/SKILL.md, .claude/skills/tt-review/SKILL.md, .trellis/spec/platforms-and-ux.md, .trellis/spec/research/dsh-0.2.2-rc.5-adaptation.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/assets/dsh-plugin/README.md, .trellis/tiny/ttlib/assets/dsh-plugin/cordis.patch.yml, .trellis/tiny/ttlib/assets/dsh-plugin/icon.svg, .trellis/tiny/ttlib/assets/dsh-plugin/index.js, .trellis/tiny/ttlib/assets/dsh-plugin/locale/en.json, .trellis/tiny/ttlib/assets/dsh-plugin/locale/zh.json, .trellis/tiny/ttlib/assets/dsh-plugin/overlay.patch.yml, .trellis/tiny/ttlib/assets/dsh-plugin/package.json, .trellis/tiny/ttlib/assets/skills/tt-review/SKILL.md, .trellis/tiny/ttlib/cli.py, .trellis/tiny/ttlib/dsh.py, .trellis/tiny/ttlib/install.py, .trellis/tiny/ttlib/launcher.py, .trellis/tiny/ttlib/ownership.py, .trellis/tiny/ttlib/skills.py, .trellis/tiny/ttlib/turn.py, AGENTS.md, README.md, README.zh.md, docs/design.md, docs/zh/skills.zh.md, src/ttlib/assets/dsh-plugin/README.md, src/ttlib/assets/dsh-plugin/cordis.patch.yml, src/ttlib/assets/dsh-plugin/icon.svg, src/ttlib/assets/dsh-plugin/index.js, src/ttlib/assets/dsh-plugin/locale/en.json, src/ttlib/assets/dsh-plugin/locale/zh.json, src/ttlib/assets/dsh-plugin/overlay.patch.yml, src/ttlib/assets/dsh-plugin/package.json, src/ttlib/assets/skills/tt-review/SKILL.md, src/ttlib/cli.py, src/ttlib/dsh.py, src/ttlib/install.py, src/ttlib/launcher.py, src/ttlib/ownership.py, src/ttlib/skills.py, src/ttlib/turn.py, tests/test_dsh.py, tests/test_skills.py, tests/test_ux_and_platforms.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK (skipped=1)
- Checks: no project checks registered
- Review: independent
- Commit: 188689a (with uncommitted changes)

## 2026-12-10 10:33
- Reason: Document upgrade, finish, skill, and test conventions in managed-files.md, workflow-recording.md, skill-authoring.md, and testing.md, and link them and both research notes from index.md.
- Changed: .trellis/spec/index.md, .trellis/spec/managed-files.md, .trellis/spec/skill-authoring.md, .trellis/spec/testing.md, .trellis/spec/workflow-recording.md
- Verify: none — specs only
- Checks: no project checks registered
- Review: self
- Commit: 0c243cc (with uncommitted changes)
