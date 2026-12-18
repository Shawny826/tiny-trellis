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

## 2026-12-09 18:13
- Reason: Allow interactive tt init on initialized projects to detect and add/remove platforms with hook, CLAUDE.md import, and exclude cleanup (updated .trellis/spec/platforms-and-ux.md, docs/design.md, READMEs)
- Changed: .trellis/spec/platforms-and-ux.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/hookconfig.py, .trellis/tiny/ttlib/install.py, .trellis/tiny/ttlib/managed.py, .trellis/tiny/ttlib/ownership.py, README.md, README.zh.md, docs/design.md, src/ttlib/hookconfig.py, src/ttlib/install.py, src/ttlib/managed.py, src/ttlib/ownership.py, tests/test_managed.py, tests/test_ux_and_platforms.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK (skipped=1)
- Checks: no project checks registered
- Review: self
- Commit: 0c243cc (with uncommitted changes)

## 2026-12-10 09:58
- Reason: Upgrade interactive tt init platform selector to a zero-dependency inline checkbox TUI (arrow keys + Space + Enter) with plain-text fallback (updated src/ttlib/tui.py, src/ttlib/install.py, tests/test_tui.py, READMEs, docs/design.md, .trellis/spec/platforms-and-ux.md)
- Changed: .trellis/spec/platforms-and-ux.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/install.py, .trellis/tiny/ttlib/tui.py, README.md, README.zh.md, docs/design.md, src/ttlib/install.py, src/ttlib/tui.py, tests/test_tui.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK (skipped=1)
- Checks: no project checks registered
- Review: self
- Commit: 0c243cc (with uncommitted changes)

## 2026-12-10 10:24
- Reason: Add concise Chinese summaries ahead of English triggers in all 10 SKILL.md descriptions and update .trellis/spec/platforms-and-ux.md, docs/design.md, and tests/test_skills.py
- Changed: .agents/skills/tt-bootstrap/SKILL.md, .agents/skills/tt-brainstorm/SKILL.md, .agents/skills/tt-continue/SKILL.md, .agents/skills/tt-digest/SKILL.md, .agents/skills/tt-finish/SKILL.md, .agents/skills/tt-grillme/SKILL.md, .agents/skills/tt-record/SKILL.md, .agents/skills/tt-review/SKILL.md, .agents/skills/tt-status/SKILL.md, .agents/skills/tt-task/SKILL.md, .claude/skills/tt-bootstrap/SKILL.md, .claude/skills/tt-brainstorm/SKILL.md, .claude/skills/tt-continue/SKILL.md, .claude/skills/tt-digest/SKILL.md, .claude/skills/tt-finish/SKILL.md, .claude/skills/tt-grillme/SKILL.md, .claude/skills/tt-record/SKILL.md, .claude/skills/tt-review/SKILL.md, .claude/skills/tt-status/SKILL.md, .claude/skills/tt-task/SKILL.md, .dsh/skills/tt-bootstrap/SKILL.md, .dsh/skills/tt-brainstorm/SKILL.md, .dsh/skills/tt-continue/SKILL.md, .dsh/skills/tt-digest/SKILL.md, .dsh/skills/tt-finish/SKILL.md, .dsh/skills/tt-grillme/SKILL.md, .dsh/skills/tt-record/SKILL.md, .dsh/skills/tt-review/SKILL.md, .dsh/skills/tt-status/SKILL.md, .dsh/skills/tt-task/SKILL.md, .trellis/spec/platforms-and-ux.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/assets/skills/tt-bootstrap/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-brainstorm/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-continue/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-digest/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-finish/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-grillme/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-record/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-review/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-status/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-task/SKILL.md, docs/design.md, src/ttlib/assets/skills/tt-bootstrap/SKILL.md, src/ttlib/assets/skills/tt-brainstorm/SKILL.md, src/ttlib/assets/skills/tt-continue/SKILL.md, src/ttlib/assets/skills/tt-digest/SKILL.md, src/ttlib/assets/skills/tt-finish/SKILL.md, src/ttlib/assets/skills/tt-grillme/SKILL.md, src/ttlib/assets/skills/tt-record/SKILL.md, src/ttlib/assets/skills/tt-review/SKILL.md, src/ttlib/assets/skills/tt-status/SKILL.md, src/ttlib/assets/skills/tt-task/SKILL.md, tests/test_skills.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK (skipped=1)
- Checks: no project checks registered
- Review: self
- Commit: 0c243cc (with uncommitted changes)

## 2026-12-10 10:33
- Reason: Document upgrade, finish, skill, and test conventions in managed-files.md, workflow-recording.md, skill-authoring.md, and testing.md, and link them and both research notes from index.md.
- Changed: .trellis/spec/index.md, .trellis/spec/managed-files.md, .trellis/spec/skill-authoring.md, .trellis/spec/testing.md, .trellis/spec/workflow-recording.md
- Verify: none — specs only
- Checks: no project checks registered
- Review: self
- Commit: 0c243cc (with uncommitted changes)

## 2026-12-10 11:13
- Reason: Correct the test line references in managed-files.md and skill-authoring.md to match the published test definitions.
- Changed: .trellis/spec/managed-files.md, .trellis/spec/skill-authoring.md
- Verify: `git grep -Fq '[Marker and CRLF tests](../../tests/test_managed.py#L23)' HEAD -- .trellis/spec/managed-files.md && git grep -Fq '[Coverage test](../../tests/test_skills.py#L44)' HEAD -- .trellis/spec/skill-authoring.md && git grep -Fq '[Platform installation tests](../../tests/test_skills.py#L50)' HEAD -- .trellis/spec/skill-authoring.md` — exit 0 — no output
- Checks: no project checks registered
- Review: self
- Commit: c2097cf (with uncommitted changes)

## 2026-12-10 17:01
- Reason: Add the weekly upstream tag watch (script, baseline, workflow, tests) as an intermediate step of the upstream watch task; independent review still pending
- Changed: .github/scripts/upstream_watch.py, .github/upstream-watch.json, .github/workflows/upstream-watch.yml, .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md, tests/test_upstream_watch.py
- Verify: `python -m unittest discover -s tests -p test_upstream_watch.py` — exit 0 — OK
- Checks: no project checks registered
- Review: self
- Task: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Commit: c2097cf (with uncommitted changes)

## 2026-12-10 17:52
- Reason: Record independent review and targeted verification of the upstream tag watch
- Changed: .github/scripts/upstream_watch.py, .github/scripts/upstream_watch_core.py, .github/scripts/upstream_watch_io.py, .github/workflows/upstream-watch.yml, .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md, tests/test_upstream_watch.py, tests/test_upstream_watch_flow.py
- Verify: `python -m unittest discover -s tests -p 'test_upstream_watch*.py' && python .github/scripts/upstream_watch.py --dry-run` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Task: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Commit: c2097cf (with uncommitted changes)

## 2026-12-10 17:56
- Reason: Record the first evaluation in .trellis/spec/research/upstream-watch-round-1.md and the procedure in .trellis/spec/upstream-watch.md, index both, and advance .github/upstream-watch.json through mini-trellis v0.4.6
- Changed: .github/upstream-watch.json, .trellis/spec/index.md, .trellis/spec/research/upstream-watch-round-1.md, .trellis/spec/upstream-watch.md, .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Verify: `python -m unittest discover -s tests -p 'test_upstream_watch*.py' && python .github/scripts/upstream_watch.py --dry-run` — exit 0 — OK
- Checks: no project checks registered
- Review: independent
- Task: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Commit: c2097cf (with uncommitted changes)

## 2026-12-11 09:26
- Reason: Record the maintainer selections and implementation approval gate in the research note and active task for Claude Code handoff
- Changed: .trellis/spec/research/upstream-watch-round-1.md, .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md, .trellis/workspace/rollbin/tiny-journal.md
- Verify: `python -B -c 'from pathlib import Path; note = Path(".trellis/spec/research/upstream-watch-round-1.md").read_text(encoding="utf-8"); task = Path(".trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md").read_text(encoding="utf-8"); assert note.count(" | adopt | ") == 2; assert "1. **Clean up registrations for missing legacy hook scripts.**" in note; assert "2. **Recognize direct legacy hook calls with script arguments.**" in note; assert "explicit maintainer approval before implementation" in note; assert "Wait for explicit maintainer approval before implementing either change" in task; assert "v0.5.0-rc.1" in task and "second run" in task; print("Two distinct follow-ups and implementation approval recorded. GitHub acceptance remains listed.")'` — exit 0 — Two distinct follow-ups and implementation approval recorded. GitHub acceptance remains listed.
- Checks: no project checks registered
- Review: self
- Task: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Commit: c2097cf (with uncommitted changes)

## 2026-12-11 10:53
- Reason: Migration change 1 (mini-trellis v0.4.6 follow-up): manifest-owned hook and statusLine registrations are removed even when the script is already missing, with exact project-relative path ownership and a quote-aware hook command parser
- Changed: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md, .trellis/tasks/2026-12-11-migration-hook-cleanup-follow-ups-from-mini-trellis-v0-4-6.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/hookcommand.py, .trellis/tiny/ttlib/migrate.py, .trellis/tiny/ttlib/upstream.py, README.md, README.zh.md, docs/design.md, src/ttlib/hookcommand.py, src/ttlib/migrate.py, src/ttlib/upstream.py, tests/test_migrate.py, tests/test_upstream_hooks.py
- Verify: `python -m unittest discover -s tests -p test_migrate.py && python -m unittest discover -s tests -p test_upstream_hooks.py` — exit 0 — OK (skipped=1)
- Checks: no project checks registered
- Review: independent
- Task: .trellis/tasks/2026-12-11-migration-hook-cleanup-follow-ups-from-mini-trellis-v0-4-6.md
- Commit: c2097cf (with uncommitted changes)

## 2026-12-11 11:50
- Reason: Migration change 2 (mini-trellis v0.4.6 follow-up): direct legacy hook calls with ordinary arguments are removed; other hooks that mention an owned script are kept verbatim and listed under Kept for manual review instead of stopping the migration
- Changed: .trellis/tasks/2026-12-11-migration-hook-cleanup-follow-ups-from-mini-trellis-v0-4-6.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/hookcommand.py, .trellis/tiny/ttlib/migrate.py, .trellis/tiny/ttlib/upstream.py, README.md, README.zh.md, docs/design.md, src/ttlib/hookcommand.py, src/ttlib/migrate.py, src/ttlib/upstream.py, tests/test_migrate.py, tests/test_upstream_hooks.py
- Verify: `python -m unittest discover -s tests` — exit 0 — OK (skipped=2)
- Checks: no project checks registered
- Review: independent
- Task: .trellis/tasks/2026-12-11-migration-hook-cleanup-follow-ups-from-mini-trellis-v0-4-6.md
- Commit: c2097cf (with uncommitted changes)

## 2026-12-11 11:52
- Reason: Close the migration hook cleanup task: record the rules in .trellis/spec/upstream-migration.md (linked from .trellis/spec/index.md) and the final acceptance check in the task file
- Changed: .trellis/spec/index.md, .trellis/spec/upstream-migration.md, .trellis/tasks/2026-12-11-migration-hook-cleanup-follow-ups-from-mini-trellis-v0-4-6.md
- Verify: none — Docs-only: spec, index, and task file; code was verified by the change 2 finish (full suite OK)
- Checks: no project checks registered
- Review: independent
- Task: .trellis/tasks/2026-12-11-migration-hook-cleanup-follow-ups-from-mini-trellis-v0-4-6.md
- Commit: c2097cf (with uncommitted changes)

## 2026-12-11 14:34
- Reason: 修复 CI：测试在快机器上两次 init 撞同一秒备份名；Linux runner 固定 ubuntu-24.04 以保留 Python 3.9
- Changed: .github/workflows/test.yml, tests/test_ux_and_platforms.py
- Verify: `python -m unittest discover -s tests -p "test_ux_and_platforms.py"` — exit 0 — OK
- Checks: no project checks registered
- Review: self
- Task: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Commit: e0ce3ff (with uncommitted changes)

## 2026-12-14 17:02
- Reason: Add task-close review-waiver gate (--review-waived) to finish/tt-finish, broaden tt-task to complex multi-step work, and fix outdated Antigravity/design docs
- Changed: .agents/skills/tt-brainstorm/SKILL.md, .agents/skills/tt-continue/SKILL.md, .agents/skills/tt-finish/SKILL.md, .agents/skills/tt-grillme/SKILL.md, .agents/skills/tt-review/SKILL.md, .agents/skills/tt-task/SKILL.md, .claude/skills/tt-brainstorm/SKILL.md, .claude/skills/tt-continue/SKILL.md, .claude/skills/tt-finish/SKILL.md, .claude/skills/tt-grillme/SKILL.md, .claude/skills/tt-review/SKILL.md, .claude/skills/tt-task/SKILL.md, .dsh/skills/tt-brainstorm/SKILL.md, .dsh/skills/tt-continue/SKILL.md, .dsh/skills/tt-finish/SKILL.md, .dsh/skills/tt-grillme/SKILL.md, .dsh/skills/tt-review/SKILL.md, .dsh/skills/tt-task/SKILL.md, .trellis/spec/workflow-recording.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/assets/agents-block.md, .trellis/tiny/ttlib/assets/skills/tt-brainstorm/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-continue/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-finish/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-grillme/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-review/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-task/SKILL.md, .trellis/tiny/ttlib/cli.py, .trellis/tiny/ttlib/finish.py, .trellis/tiny/ttlib/tasks.py, AGENTS.md, README.md, README.zh.md, docs/design.md, docs/zh/agents-block.zh.md, docs/zh/skills.zh.md, src/ttlib/assets/agents-block.md, src/ttlib/assets/skills/tt-brainstorm/SKILL.md, src/ttlib/assets/skills/tt-continue/SKILL.md, src/ttlib/assets/skills/tt-finish/SKILL.md, src/ttlib/assets/skills/tt-grillme/SKILL.md, src/ttlib/assets/skills/tt-review/SKILL.md, src/ttlib/assets/skills/tt-task/SKILL.md, src/ttlib/cli.py, src/ttlib/finish.py, src/ttlib/tasks.py, tests/test_ux_and_platforms.py, tests/test_workflow.py
- Verify: `python3 -m unittest discover -s tests` — exit 0 — OK (skipped=5)
- Checks: no project checks registered
- Review: independent
- Task: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Commit: 609a572 (with uncommitted changes)

## 2026-12-17 16:48
- Reason: Clarify shared agent workflow scope and tt-review exception in design documentation
- Changed: docs/design.md
- Verify: `python3 -m unittest discover -s tests && git diff --check` — exit 0 — OK (skipped=5)
- Checks: no project checks registered
- Review: self
- Task: .trellis/tasks/2026-12-10-upstream-update-watch-for-trellis-and-mini-trellis.md
- Commit: 609a572 (with uncommitted changes)

## 2026-12-18 10:30
- Reason: Fix finish task attribution and correct the 2026-12-17 design entry that was linked to the unrelated upstream-watch task
- Changed: .agents/skills/tt-continue/SKILL.md, .agents/skills/tt-finish/SKILL.md, .claude/skills/tt-continue/SKILL.md, .claude/skills/tt-finish/SKILL.md, .dsh/skills/tt-continue/SKILL.md, .dsh/skills/tt-finish/SKILL.md, .trellis/spec/workflow-recording.md, .trellis/tiny/manifest.json, .trellis/tiny/ttlib/assets/skills/tt-continue/SKILL.md, .trellis/tiny/ttlib/assets/skills/tt-finish/SKILL.md, .trellis/tiny/ttlib/cli.py, .trellis/tiny/ttlib/finish.py, README.md, README.zh.md, docs/design.md, docs/zh/skills.zh.md, src/ttlib/assets/skills/tt-continue/SKILL.md, src/ttlib/assets/skills/tt-finish/SKILL.md, src/ttlib/cli.py, src/ttlib/finish.py, tests/test_workflow.py
- Verify: `python3 -m unittest discover -s tests && git diff --check && cmp -s src/tt.py src/ttlib/assets/tt.py && cmp -s src/ttlib/finish.py .trellis/tiny/ttlib/finish.py && cmp -s src/ttlib/cli.py .trellis/tiny/ttlib/cli.py` — exit 0 — OK (skipped=5)
- Checks: no project checks registered
- Review: self
- Commit: 609a572 (with uncommitted changes)
