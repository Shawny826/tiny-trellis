# Platform, install, and status UX upgrade
- Status: closed
- Goal: Upgrade tiny-trellis with a two-tier platform architecture (`generic` base + `claude`, `codex`, `antigravity`), novice-friendly self-contained installation and guided `tt init` with cross-machine `.runtime` self-healing, and bilingual (`en`/`zh`) human-facing status views and CLI task/log commands.
- Acceptance criteria:
  - `tt init` supports `--generic`, `--claude`, `--codex`, `--antigravity`, and `--all`; interactive fresh `init` auto-detects installed tools for selection, offers to initialize Git / an initial empty commit when missing, and checks `git user.name` upfront.
  - `antigravity` platform writes `.agents/skills/`, `.agents/hooks.json` (excluded via `.git/info/exclude`), and handles `SessionStart` (`injectSteps` with English model `systemMessage` + localized `metadata.user_markdown` card) and `Stop` (`decision: continue|allow` with `continuationActive` loop guard).
  - `claude` platform does not auto-inject a CLI-only `statusLine` into `.claude/settings.local.json` (preserving `tt status --bar` as an optional on-demand command); `tt-review` includes a portable reviewer reference so platforms without static agent files (such as Antigravity) can dispatch an independent reviewer with the same prompt.
  - `tt install` copies runtime files into `~/.tiny-trellis/` (or `--home-dir` / `TT_HOME`) so deleting the source checkout does not break `tt`, supports `--dev` to link directly to a checkout, and supports adding the launcher directory to user `PATH` (`winreg` on Windows, shell profile on POSIX).
  - Running `status`, `check`, `task`, or `finish` on a cloned installed repository with missing `.trellis/tiny/.runtime/` auto-creates `local.json` and initializes `state.json` baseline from `HEAD` instead of crashing.
  - Human-facing CLI commands (`tt status`, `tt task list [--all]`, `tt log [-n N]`, `tt init` prompts, and status bars/cards) support `en` and `zh` via `--lang`, `TT_LANG`, or OS locale detection, while keeping model-facing prompts/skills/hook messages in English.
  - `python -m unittest discover -s tests` passes with tests covering all new platforms, installer modes, `.runtime` self-healing, CLI views, and `en`/`zh` output; `docs/design.md`, `README.md`, and `docs/zh/` are updated to match.

## Done
- Clarified scope and architecture across platform support, installation/init UX, status feedback, and UI language with the user (`tt-brainstorm`).
- Recorded confirmed rules in `.trellis/spec/platforms-and-ux.md` and `.trellis/spec/index.md` (`tt-record`), and updated `docs/design.md` and `README.md`.
- Implemented `ttlib/i18n.py` (`en`/`zh` resolution) and eager `.runtime/` self-healing (`ensure_runtime` across `status`, `check`, `task`, `finish`, `log`).
- Implemented two-tier platform support (`generic`, `claude`, `codex`, `antigravity`), Antigravity `.agents/hooks.json` (`SessionStart` + `Stop`), portable reviewer reference in `tt-review`, and removed default `statusLine` injection from Claude Code.
- Upgraded `tt install` / `tt uninstall` (`~/.tiny-trellis/` self-contained copy, `--dev` checkout link, user `PATH` helper, and cwd-checkout detection when invoked from an installed copy) and guided `tt init` (platform picker + Git / `user.name` / empty-commit onboarding).
- Added human-readable `tt status`, `tt task list [--all]`, `tt log [-n N]`, optional `tt status --bar`, and 1-line report guidance in `agents-block.md` (`docs/zh/` synced).
- Ran independent blind review via `tiny_trellis_reviewer` (`tt-review`) and fixed all 5 confirmed findings (3 medium, 2 low) with regression tests.

## Next
- None (all acceptance criteria met and verified; ready to close and sync repository copy).

## Decisions
- **Two-tier platform support**: Maintain a universal `generic` base (`AGENTS.md` + `.agents/skills/` + `.trellis/`) for broad agent compatibility, plus deep native integrations (hooks, status UI, reviewer) for `claude`, `codex`, and `antigravity`. Rejected maintaining per-IDE custom configurators for dozens of editors or dropping native hooks completely.
- **Self-contained global install + `--dev` link**: `tt install` copies `tt.py` and `ttlib/` into `~/.tiny-trellis/` by default so moving/deleting a temporary clone never breaks `tt`, offers user-level `PATH` setup, and provides `--dev` for pointing directly at a development checkout. Rejected bringing back `pyproject.toml`/`pip` as the primary path.
- **Guided `tt init` + `.runtime` self-healing**: Interactive fresh `tt init` pre-selects detected platforms, offers to initialize Git and an initial empty commit if missing, and validates `git user.name` upfront; cloned projects missing `.trellis/tiny/.runtime/` eagerly heal both `local.json` and `state.json` (`HEAD` baseline) on any workflow command.
- **Zero-token status visibility + CLI dashboard**: Add `tt task list`, `tt log`, human-readable `tt status` (plus optional `tt status --bar` without auto-injecting a CLI-only `statusLine` into `.claude/settings.local.json`, since IDE/GUI users never see it and TUI polling spawns unnecessary snapshot subprocesses), Antigravity `SessionStart` `user_markdown` card, and concise 1-line reporting only at key events (task creation/closure and `finish`).
- **English for models, bilingual (`en`/`zh`) for humans**: Keep `AGENTS.md` managed block, skills, reviewer, and model-facing `--hook` prompts in English (never hardcoding `model` or `reasoning_effort`); human-facing CLI wizard, dashboards, and inline cards support `en` and `zh` (resolved from `--lang`, `TT_LANG`, or OS locale).
