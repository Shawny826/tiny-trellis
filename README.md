# tiny-trellis (tt)

A lightweight project workflow for coding agents — with native integrations for **Claude Code**, **Codex**, and **Antigravity**, plus a universal `AGENTS.md` + `.agents/skills/` base for other tools (Cursor, Windsurf, OpenCode, etc.). The design rationale is in [`docs/design.md`](docs/design.md); Chinese reading copies of the managed block, the skills, and the reviewer are in [`docs/zh/`](docs/zh/).

Requirements: Python 3.9 or newer (standard library only) and Git. On Windows, verification commands run in Git Bash; if Git Bash isn't installed, PowerShell 7 is used.

Human-facing CLI prompts, dashboards, and status bars support English (`en`) and Chinese (`zh`), detected automatically from your OS locale or overridden with `--lang en|zh` or `TT_LANG`.

## Installing the `tt` command (once per machine)

Clone tiny-trellis, then run its launcher from the checkout (no pip or network download required):

```bash
git clone <repository url> tiny-trellis
cd tiny-trellis
./tt install
```

In cmd or PowerShell, the last step is `.\tt install`.

- By default, `tt install` copies `tt.py` and `ttlib/` into `~/.tiny-trellis/` (override with `--home-dir <folder>` or `TT_HOME`) and writes launchers into a folder on `PATH` (on Windows the interpreter's `Scripts` folder, elsewhere `~/.local/bin`, or `--bin-dir <folder>`). Deleting or moving the cloned folder afterwards does not break `tt`.
- When working on tiny-trellis itself, pass `./tt install --dev` to link the launcher directly to your checkout so edits and `git pull` take effect immediately.
- If the launcher folder is not on `PATH` yet, `tt install` offers to add it to your user `PATH` (`--add-path` to add without prompting, `--no-modify-path` to skip).
- It never overwrites a `tt` or home folder that it did not create. `tt uninstall` removes only its own launchers and runtime copy.
- Pass `--python <path>` to `install` to pick a specific Python 3.9+ interpreter. If no Python 3.9+ is found, the launcher points to https://www.python.org/downloads/.

Check it in a new terminal with `tt --version`.

## Setting up a project

Run this from your project's root directory:

```bash
tt init
```

- In an interactive terminal, a fresh `tt init` detects installed platforms on your machine, lets you pick which ones to set up (`Claude Code`, `Codex`, `Antigravity`, or the `Generic` base), and offers to run `git init`, set `git user.name`, and create an initial empty commit if the folder is not a ready Git repository yet.
- Non-interactive flags: `--claude`, `--codex`, `--antigravity`, `--generic`, `--all` (all three native platforms), and `-y` / `--yes` (accept defaults without prompting).
- Once it finishes, start a new agent session. In Codex, also review and trust the hooks with `/hooks` before they take effect.
- Use `--dry-run` to list the changes without writing anything.
- If the project has an upstream Trellis installation, `init` shows the migration plan and asks before going ahead. See "Migrating from Trellis" below.

## Upgrading a project & multi-machine clones

Update tiny-trellis (`./tt install` from an updated checkout, or `git pull` when installed with `--dev`), then run in each project:

```bash
tt update
```

(`tt init` does the same for an already installed project, and also adds platforms when passed flags such as `tt init --antigravity`.)

- Owned files (`.trellis/tiny/` CLI copy, skills, reviewer agents) are tracked by content hash in `.trellis/tiny/manifest.json`. Unchanged files are upgraded and backed up in `.trellis/tiny/.backup-<time>/`; hand-edited files stop the upgrade unless `--force` (back up and overwrite) or `--keep` is given.
- Deleted skill or agent files stay deleted; deleted tiny-trellis code is restored. Retired files from older versions move to the backup folder, and empty parent folders are cleaned up.
- When you clone an installed project onto another machine without running `tt init` yet, `status`, `task`, `check`, and `finish` automatically recreate `.trellis/tiny/.runtime/` (seeding the baseline from `HEAD`); run `tt init` once on that machine to write local editor hooks.

What `init` writes:

| Location | Contents | Committed |
|---|---|---|
| `.trellis/tiny/` | The CLI copy the hooks run, `config.json` (version and platforms), and `manifest.json` (hashes of owned files) | Yes |
| `.trellis/tiny/.runtime/`, `.trellis/tiny/.backup-*/` | This machine's interpreter, shell, and baseline snapshot; backups from upgrades | No |
| `.trellis/spec/index.md` | Knowledge index template (only when the file doesn't exist) | Yes |
| `AGENTS.md` | The managed block (only the content between the markers is replaced) | Yes |
| `.claude/CLAUDE.md` | `@../AGENTS.md` import line (or `@AGENTS.md` in root `CLAUDE.md` if one already exists) | Yes |
| `.claude/agents/`, `.codex/agents/` | Reviewer subagent definitions (on Antigravity, `tt-review` uses `.trellis/tiny/ttlib/assets/reviewer.md`) | Yes |
| `.claude/skills/tt-*/`, `.agents/skills/tt-*/` | The ten skills (`.claude/skills/` for Claude Code; `.agents/skills/` shared by Codex, Antigravity, and Generic) | Yes |
| `.claude/settings.local.json`, `.codex/hooks.json`, `.agents/hooks.json` | Platform hooks (contain machine-specific paths) | No, excluded via `.git/info/exclude` |

## Migrating from Trellis

Commit or stash your work first, then run `tt init` as usual (or `tt init --dry-run` to preview, `tt init --migrate` to skip the terminal prompt).

Nothing is deleted. Working from upstream's `.trellis/.template-hashes.json` (version 2):
- Upstream-installed files move into `.trellis/archive/upstream-<time>/` under their original relative paths.
- Upstream hooks and `statusLine` are removed from `.claude/settings.json` and `.codex/hooks.json`, and `TRELLIS:START`…`TRELLIS:END` is removed from `AGENTS.md`; everything removed is recorded verbatim in `MIGRATION.md`.
- `.trellis/spec/`, `.trellis/tasks/`, and `.trellis/workspace/` stay in place, with old tasks indexed in `.trellis/spec/upstream-tasks.md`.

## Commands

Inspecting workflow state from your terminal:

```bash
tt status
tt task list --all
tt log -n 5
```

Commands run by the agent (or manually via `.trellis/tiny/tt.py`):

```bash
python3 .trellis/tiny/tt.py status
python3 .trellis/tiny/tt.py task new "Retry policy refactor"
python3 .trellis/tiny/tt.py task close 2026-12-01-retry-policy-refactor
python3 .trellis/tiny/tt.py finish --reason "One sentence explaining the change" --verify "python -m unittest discover -s tests" --review self
python3 .trellis/tiny/tt.py check
```

- `finish` runs project checks first, then the verification command. If either fails, nothing is recorded. Use `--no-verify "<reason>"` only when nothing is executable.
- `finish` does not commit; it records the commit hash and working tree snapshot at that moment.

## Skills

The managed block in `AGENTS.md` keeps only the rules that always apply; detailed procedures load on demand via skills:

| Skill | Used for | Invoked by |
|---|---|---|
| `tt-brainstorm` | Settling an ambiguous request one question at a time | The agent, or you |
| `tt-task` | Creating a cross-session task | The agent, or you |
| `tt-continue` | Resuming and updating a cross-session task | The agent, or you |
| `tt-finish` | Wrapping up completed work or closing/abandoning a cross-session task | The agent, or you |
| `tt-review` | Independent review of a high-risk change through a reviewer subagent | The agent, or you |
| `tt-record` | Writing a confirmed decision or a lesson from a fix into `.trellis/spec/` | The agent, or you |
| `tt-digest` | Distilling old tasks and journals into specs, one topic at a time | You only |
| `tt-bootstrap` | Writing the first specs and the knowledge index from the repository | You only |
| `tt-grillme` | Questioning a plan branch by branch until nothing is left open | You only |
| `tt-status` | Read-only overview of active tasks, unrecorded changes, and recent finishes | You only |

## Project checks

Put Python scripts in `.trellis/tiny/checks/` (files starting with `_` are ignored), then run `tt init` again to register the end-of-turn `Stop` hook.

- Input on `stdin`: `{"root": "<project root>", "changed_files": ["<relative path>", ...]}` (changes since the last `finish`, deletions included).
- Exit codes: `0` passes, `1` fails (output is shown to the agent), and any other code reports a broken check.

## Running the tests

```bash
python -m unittest discover -s tests
```
