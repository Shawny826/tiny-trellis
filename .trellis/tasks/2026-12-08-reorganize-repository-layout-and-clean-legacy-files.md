# Reorganize repository layout and clean legacy files
- Status: closed
- Goal: Reorganize this self-hosted tiny-trellis repository into a clean `src/` + `bin/` top-level layout with no CLI scripts at root, and remove obsolete TypeScript / upstream Trellis legacy files and stale config rules while keeping `ttlib/` module structure and installed runtime layouts (`.trellis/tiny/`, `~/.tiny-trellis/`) unchanged.
- Acceptance criteria:
  - Repository root has no `tt`, `tt.cmd`, `tt.py`, or `ttlib/`; Python source lives in `src/ttlib/` with `src/tt.py` matching `src/ttlib/assets/tt.py`, and checkout launchers live at `bin/tt` (LF) and `bin/tt.cmd` (CRLF).
  - Running `./bin/tt --version` (Bash) and `.\bin\tt.cmd --version` (cmd/PowerShell), plus `tt install` (default copy to `--home-dir`, `--dev` checkout link, and cwd-based install from an installed copy), all pass and target `src/tt.py` / `src/ttlib/`.
  - All TypeScript / upstream Trellis working-tree leftovers are removed (`.trellis/archive/upstream-20261119-173834/`, `.trellis/spec/{backend,frontend,guides}/`, `.trellis/spec/upstream-tasks.md`, `.trellis/tasks/00-bootstrap-guidelines/`, `.trellis/tasks/archive/2026-09/`, `.trellis/workspace/index.md`, `.trellis/workspace/rollbin/{index.md,journal-1.md}`, `.trellis/.gitignore`), and `.gitignore`, `.gitattributes`, and `.codex/config.toml` keep only active tiny-trellis rules and comments.
  - `AGENTS.md`, `README.md`, `README.zh.md`, `docs/design.md`, and `.trellis/spec/` (`index.md` and layout rule) match the new `src/` + `bin/` structure and `./bin/tt install` / `.\bin\tt install` commands, and this repo's self-hosted `.trellis/tiny/` copy is synced via `python3 src/tt.py update`.
  - `python -m unittest discover -s tests` passes with regression tests covering `bin/` launchers, `src/` checkout install, and `src/tt.py` parity with `src/ttlib/assets/tt.py`; `python3 .trellis/tiny/tt.py status` works; independent review via `tt-review` completes with all confirmed findings fixed.

## Done
- Clarified scope, top-level `src/` + `bin/` layout, and full removal of TS/upstream legacy files with the user (`tt-brainstorm`).
- Verified baseline tests pass (`python -m unittest discover -s tests`: 127 tests OK, 2 skipped).
- Moved `ttlib/` and `tt.py` into `src/` (`src/ttlib/`, `src/tt.py`) and moved checkout launchers into `bin/` (`bin/tt` with LF and git mode `100755`, `bin/tt.cmd` with CRLF); verified `bin/tt --version` in Git Bash and `bin/tt.cmd --version` in cmd.
- Updated `src/ttlib/launcher.py` (`_locate_checkout_source` checks `cwd/src/` then `cwd/`), `.gitattributes`, and `tests/` (`support.py`, `test_init.py`, `test_launcher.py`, `test_skills.py`, `test_upgrade.py`, `test_ux_and_platforms.py`), adding regression assertions for clean root, LF/CRLF, POSIX executable bit, and `src/tt.py == src/ttlib/assets/tt.py`.
- Removed obsolete TypeScript / upstream Trellis working-tree files (`.trellis/archive/`, `.trellis/spec/{backend,frontend,guides,upstream-tasks.md}`, `.trellis/tasks/{00-bootstrap-guidelines,archive}`, `.trellis/workspace/{index.md,rollbin/index.md,rollbin/journal-1.md}`, `.trellis/.gitignore`), cleaned `.gitignore` and `.codex/config.toml`, updated `.trellis/spec/index.md`, and recorded confirmed layout rules in `.trellis/spec/repo-layout.md`.
- Updated `AGENTS.md`, `README.md`, `README.zh.md`, `docs/design.md`, `docs/zh/*.md`, and `.github/workflows/test.yml`; synced this repo's self-hosted `.trellis/tiny/` copy via `python3 src/tt.py update`.
- Passed full test suite (`python -m unittest discover -s tests`: 130 tests OK, 3 skipped) and completed independent blind review via `tiny_trellis_reviewer` (`Verdict: pass`, 2 confirmed low findings).
- Fixed both confirmed review findings: hardened `bin/tt` against exported `CDPATH` (`CDPATH= cd -- ...`) and updated the remaining `.\tt install` mention in `docs/design.md` §7.8.

## Next
- None (all acceptance criteria met, reviewed, and verified; ready to close and record via `tt-finish`).

## Decisions
- **Scope**: Reorganize top-level layout and clean TypeScript / upstream Trellis leftovers; keep `ttlib/` internal module layout flat and keep standard `tt init` self-hosting (`.trellis/tiny/`). Rejected splitting `ttlib/` into subpackages or changing self-hosting mechanics to avoid unnecessary churn.
- **Top-level layout (`src/` + `bin/`)**: Move `ttlib/` and `tt.py` into `src/` (`src/ttlib/`, `src/tt.py`) and move fresh-checkout launchers to `bin/tt` and `bin/tt.cmd`. Rejected `scripts/install.*` (loses general checkout `./bin/tt <cmd>` usage) and removing shell/cmd launchers entirely (forces users to pick the right Python executable on first install).
- **Assumptions**:
  - `src/tt.py` stays identical to `src/ttlib/assets/tt.py` (enforced by a unit test) so `bin/tt` / `bin/tt.cmd` invoke `src/tt.py` directly without setting `PYTHONPATH` (avoiding environment leakage into `finish --verify` subprocesses).
  - Installed runtime layouts inside target projects (`.trellis/tiny/tt.py` + `.trellis/tiny/ttlib/`) and global installs (`~/.tiny-trellis/tt.py` + `~/.tiny-trellis/ttlib/`) remain unchanged for full backward compatibility.
  - `src/ttlib/launcher.py` prefers `cwd/src/tt.py` + `cwd/src/ttlib/` when discovering a checkout from `cwd`, keeping a fallback to `cwd/tt.py` + `cwd/ttlib/` for older checkouts.
- **Legacy removal**: Remove all ~65 TypeScript / upstream Trellis files from the working tree (relying on Git history for archival lookup) and clean stale rules/comments in `.gitignore`, `.gitattributes`, and `.codex/config.toml` (retaining `project_doc_fallback_filenames = ["AGENTS.md"]` and `[agents] max_depth = 1`). Rejected keeping `.trellis/archive/` or old tasks in the working tree.
