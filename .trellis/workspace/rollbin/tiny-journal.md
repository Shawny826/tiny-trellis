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
