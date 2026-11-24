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
