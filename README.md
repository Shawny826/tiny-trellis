# tiny-trellis (tt)

English | [中文](README.zh.md)

A lightweight project workflow for coding agents — with native integrations for **Claude Code**, **Codex**, **Antigravity**, and **DeepSeek Harness**, plus a universal `AGENTS.md` + `.agents/skills/` base for other tools (Cursor, Windsurf, OpenCode, etc.). The design rationale is in [`docs/design.md`](docs/design.md); Chinese reading copies of the managed block, the skills, and the reviewer are in [`docs/zh/`](docs/zh/).

Human-facing CLI prompts, dashboards, and status bars support English (`en`) and Chinese (`zh`), detected automatically from your OS locale or overridden with `--lang en|zh` or `TT_LANG`.

## Requirements

- **Python 3.9 or newer** (standard library only; no `pip` or network access needed after cloning)
- **Git**
- **Windows shell**: verification commands run in Git Bash; if Git Bash isn't installed, PowerShell 7 is used
- **At least one supported agent**: Claude Code, Codex, Antigravity, DeepSeek Harness (`>=0.2.2-rc.5`), or any tool that reads `AGENTS.md` and `.agents/skills/` (such as Cursor, Windsurf, or OpenCode)

## Quick start

### 1. Deploy `tt` on a new machine (once per machine)

1. Clone this repository and run the launcher from the checkout:
   - **macOS / Linux / Git Bash**:
     ```bash
     git clone <repository url> tiny-trellis
     cd tiny-trellis
     ./bin/tt install
     ```
   - **Windows (cmd / PowerShell)**:
     ```powershell
     git clone <repository url> tiny-trellis
     cd tiny-trellis
     .\bin\tt install
     ```
   If the launcher folder is not on `PATH` yet, confirm the prompt to add it to your user `PATH` (or pass `--add-path`).
2. Open a **new terminal** and verify the installation:
   ```bash
   tt --version
   ```
   Because `tt install` copies the runtime into `~/.tiny-trellis/` by default, you can move or delete the cloned `tiny-trellis` folder afterwards.

### 2. Set up a new project

1. Go to the project root and run `tt init`:
   ```bash
   cd /path/to/your-project
   tt init
   ```
   In an interactive terminal, `tt init` lets you pick target platforms and offers to run `git init`, set `git user.name`, and create an initial empty commit if the folder is not a ready Git repository yet. For non-interactive setup, pass explicit flags such as `tt init --yes --claude --codex` (or `--antigravity`, `--dsh`, `--generic`, `--all`).
2. Commit the generated project files (`git add` and `git commit`). Machine-specific hook files are excluded automatically via `.git/info/exclude` and stay out of Git.
3. Start a **new agent session** in the project. If you use Codex, run `/hooks` in Codex to review and trust the project hooks.
4. Confirm that the session context includes the tiny-trellis status line:
   ```text
   tiny-trellis: run commands as `<prefix> .trellis/tiny/tt.py <command>`. ...
   ```
   If it is missing, run `tt status` in a terminal to check workflow state and see whether any local hook files are missing.

## Installing the `tt` command (once per machine)

Clone tiny-trellis, then run its launcher from the checkout (no `pip` or network download required):

```bash
git clone <repository url> tiny-trellis
cd tiny-trellis
./bin/tt install
```

In cmd or PowerShell, the last step is `.\bin\tt install`.

- By default, `tt install` copies `tt.py` and `ttlib/` into `~/.tiny-trellis/` (override with `--home-dir <folder>` or `TT_HOME`), mirrors the DeepSeek Harness plugin bundle to `~/.tiny-trellis/dsh-plugin/`, and writes launchers into a folder on `PATH` (on Windows the interpreter's `Scripts` folder, elsewhere `~/.local/bin`, or `--bin-dir <folder>`). Deleting or moving the cloned folder afterwards does not break `tt`.
- When working on tiny-trellis itself, pass `./bin/tt install --dev` (or `.\bin\tt install --dev`) to link the launcher directly to your checkout so edits and `git pull` take effect immediately.
- If the launcher folder is not on `PATH` yet, `tt install` offers to add it to your user `PATH` (`--add-path` to add without prompting, `--no-modify-path` to skip). It only updates user-level `PATH` and never modifies system-wide environment variables.
- It never overwrites a `tt` or home folder that it did not create. `tt uninstall` removes only its own launchers and runtime copy.
- Pass `--python <path>` to `install` to pick a specific Python 3.9+ interpreter. If no Python 3.9+ is found, the launcher points to https://www.python.org/downloads/.

Check it in a new terminal with `tt --version`.

## Setting up a project

Run this from your project's root directory:

```bash
tt init
```

- **Interactive mode**: in an interactive terminal without platform flags (and without `--yes` or `--dry-run`), `tt init` detects platforms installed on your machine or already present in the repo (`claude`, `codex`, `agy`, `dsh` on `PATH`, `$DSH_HOME/profiles`, or existing `.claude/`, `.codex/`, `.agents/hooks.json`, `.dsh/`) and opens an inline multi-select checkbox selector (`↑`/`↓` to move, `Space` to toggle, `a` to toggle all, `Enter` to confirm, `Esc` to cancel; falls back automatically to numbered input when raw TTY mode is unavailable or `TT_PLAIN_PROMPT=1` is set). On a fresh install, detected platforms are pre-checked (or `Generic` if none were detected) and `init` also offers to run `git init`, set `git user.name`, and create an initial empty commit. On an already-initialized project, currently enabled plus newly detected platforms are pre-checked, and toggling items lets you add or remove platforms (removed platforms retire their owned skills/reviewers into backup, strip tiny-trellis hook entries and Claude import lines — removing emptied files and empty folders — and prune `.git/info/exclude` for removed hook files).
- **Non-interactive flags**: `--claude`, `--codex`, `--antigravity`, `--dsh`, `--generic`, `--all` (all four native platforms), and `-y` / `--yes` (accept defaults without prompting, automatically running `git init`, setting `git user.name` from `USER`/`USERNAME` if unset, and creating an initial empty commit when needed). Without a terminal (or with `--yes`) and without platform flags, `tt init` selects detected platforms, or defaults to Claude Code and Codex if none are detected.
- **Preview**: use `--dry-run` to list the changes without writing anything (requires an existing Git repository with at least one commit).
- **Upstream Trellis**: if the project has an upstream Trellis installation, `init` shows the migration plan and asks before going ahead. See [Migrating from Trellis](#migrating-from-trellis) below.

### After `tt init`

Commit the generated project files (`.trellis/tiny/`, `.trellis/spec/index.md`, `AGENTS.md`, `.claude/CLAUDE.md`, agents, and skills), then start a **new agent session**:

- **Claude Code**: hooks are written to `.claude/settings.local.json` and activate in the next session.
- **Codex**: run `/hooks` inside Codex to review and trust `.codex/hooks.json` before hooks take effect.
- **Antigravity**: hooks are written to `.agents/hooks.json` and activate in the next session.
- **DeepSeek Harness (`>=0.2.2-rc.5`)**: skills are written to `.dsh/skills/` (outranking `.agents/skills/` with `disable-model-invocation: true` on user-only skills). Register the bundled Cordis plugin (`~/.tiny-trellis/dsh-plugin/`, or `src/ttlib/assets/dsh-plugin/` in `--dev`) once in DeepSeek Harness via **Plugins -> Add plugin** (Desktop/Web UI), `dsh plugin --profile web add <plugin-dir>` (CLI), or try without installing via `dsh web --patch <plugin-dir>/overlay.patch.yml`. `tt` never edits `$DSH_HOME` automatically; `tt status` reports whether the plugin is registered.
- **Generic** (Cursor, Windsurf, OpenCode, etc.): writes no platform hooks; the agent reads `AGENTS.md` and `.agents/skills/` and runs `.trellis/tiny/tt.py status` itself per the managed block.

To confirm hooks are working, verify that a new session receives a status line like:

```text
tiny-trellis: run commands as `<prefix> .trellis/tiny/tt.py <command>`. No active task.
```

If it does not appear, run `tt status` in a terminal — it shows the workflow dashboard and hints when local hook files are missing on this machine.

### What `init` writes

| Location | Contents | Committed |
|---|---|---|
| `.trellis/tiny/` | The CLI copy the hooks run, `config.json` (version and platforms), and `manifest.json` (hashes of owned files) | Yes |
| `.trellis/tiny/.runtime/`, `.trellis/tiny/.backup-*/` | This machine's interpreter, shell, and baseline snapshot; backups from upgrades | No |
| `.trellis/spec/index.md` | Knowledge index template (only when the file doesn't exist) | Yes |
| `AGENTS.md` | The managed block (only the content between the markers is replaced) | Yes |
| `.claude/CLAUDE.md` | `@../AGENTS.md` import line (or `@AGENTS.md` in root `CLAUDE.md` if one already exists) | Yes |
| `.claude/agents/`, `.codex/agents/` | Reviewer subagent definitions (`tt` does not yet install a static agent file for Antigravity, and DeepSeek Harness `0.2.2-rc.5` has no static agent loader; on both, `tt-review` uses `.trellis/tiny/ttlib/assets/reviewer.md`) | Yes |
| `.claude/skills/tt-*/`, `.dsh/skills/tt-*/`, `.agents/skills/tt-*/` | The ten skills (`.claude/skills/` for Claude Code; `.dsh/skills/` for DeepSeek Harness; `.agents/skills/` shared by Codex, Antigravity, and Generic) | Yes |
| `.claude/settings.local.json`, `.codex/hooks.json`, `.agents/hooks.json` | Platform hooks (contain machine-specific paths; DeepSeek Harness uses the `@tiny-trellis/dsh-plugin` Cordis bundle installed in DSH instead) | No, excluded via `.git/info/exclude` |

## Teammates and additional machines

Because hook files contain machine-specific paths and stay out of Git, a teammate (or you on another machine) sets up an already initialized repository in three steps:

1. Install `tt` on that machine once (`./bin/tt install` or `.\bin\tt install`; see [Installing the `tt` command](#installing-the-tt-command-once-per-machine)).
2. Clone the project repository.
3. Run `tt init` once in the project root to write local platform hooks for that machine (in Codex, also trust hooks with `/hooks`).

Even before running `tt init` on a fresh clone, `status`, `task`, `check`, and `finish` automatically recreate `.trellis/tiny/.runtime/` (seeding the baseline from `HEAD`), though native editor hooks will not run until `tt init` writes them locally.

## Upgrading a project

Update tiny-trellis (`./bin/tt install` or `.\bin\tt install` from an updated checkout, or `git pull` when installed with `--dev`), then run in each project:

```bash
tt update
```

(`tt init` also upgrades an already installed project: without platform flags in an interactive terminal it opens the platform selector to add or remove platforms, while explicit flags such as `tt init --antigravity` merge additively without prompting; `tt update` never prompts for platforms.)

- Owned files (`.trellis/tiny/` CLI copy, skills, reviewer agents) are tracked by content hash in `.trellis/tiny/manifest.json`. Unchanged files are upgraded and backed up in `.trellis/tiny/.backup-<time>/`; hand-edited files stop the upgrade unless `--force` (back up and overwrite) or `--keep` is given.
- Deleted skill or agent files stay deleted; deleted tiny-trellis code is restored. Retired files from older versions move to the backup folder, and empty parent folders are cleaned up.

## Uninstalling

To remove the global `tt` command from a machine, run `tt uninstall` (pass `--bin-dir`, `--home-dir`, or `--python` if you installed to custom locations). It removes only the launchers and runtime home (`~/.tiny-trellis/`) that `tt install` created and leaves all project files untouched.

To remove tiny-trellis from a project, delete the files listed in [What `init` writes](#what-init-writes) and remove the managed block between `tiny-trellis:begin` and `tiny-trellis:end` in `AGENTS.md`.

## Migrating from Trellis

Commit or stash your work first, then run `tt init` as usual (or `tt init --dry-run` to preview, `tt init --migrate` to skip the terminal prompt).

Nothing is deleted. Working from upstream's `.trellis/.template-hashes.json` (version 2):
- Upstream-installed files move into `.trellis/archive/upstream-<time>/` under their original relative paths.
- Direct upstream hook calls owned by the manifest (including calls with ordinary arguments or whose upstream script is already missing) are removed from `.claude/settings.json` and `.codex/hooks.json`, upstream `statusLine` is removed from `.claude/settings.json` only (`.codex/hooks.json` is scrubbed for hooks only), and `TRELLIS:START`…`TRELLIS:END` is removed from `AGENTS.md`; everything removed is recorded verbatim in `MIGRATION.md`. Hooks (and `.claude/settings.json` `statusLine`) that only mention an upstream script or combine it with other shell commands are kept verbatim and listed under `Kept for manual review` in `MIGRATION.md`.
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
- Pass `--task <file name>` whenever a journal entry belongs to a task, even if it is the only active task. Without it, `finish` infers a task only from task files changed in this interval, and otherwise leaves the entry unlinked.
- Closing a task in `.trellis/tasks/` with `--review self` requires `--review-waived "<reason>"` (confirming that `tt-review` was offered and waived, or why the task was abandoned without review); small changes and intermediate `tt-continue` turns do not require it.
- `finish` does not commit; it records the commit hash and working tree snapshot at that moment.

## Skills

The managed block in `AGENTS.md` keeps only the rules that always apply; detailed procedures load on demand via skills:

| Skill | Used for | Invoked by |
|---|---|---|
| `tt-brainstorm` | Settling an ambiguous request one question at a time | The agent, or you |
| `tt-task` | Creating a task file for complex multi-step or cross-session work | The agent, or you |
| `tt-continue` | Resuming and updating an active task | The agent, or you |
| `tt-finish` | Wrapping up completed work or closing/abandoning a task (proposes `tt-review` before closing) | The agent, or you |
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
