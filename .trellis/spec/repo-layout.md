# Repository layout

Confirmed rules for this repository's directory structure and self-hosting boundaries.

1. **Source lives under `src/`**: Runtime Python code lives in `src/ttlib/` and its entry script at `src/tt.py` (kept byte-identical to `src/ttlib/assets/tt.py`, verified by `tests/test_upgrade.py`), so the repository root stays free of CLI scripts and modules.
2. **Checkout launchers live under `bin/`**: Fresh-checkout launchers live at `bin/tt` (LF, POSIX executable) and `bin/tt.cmd` (CRLF), enforced by `.gitattributes` and `tests/test_launcher.py`; they invoke `src/tt.py` directly without modifying `PYTHONPATH` so verification subprocesses stay isolated.
3. **Installed runtime layouts stay flat**: Target-project installs (`.trellis/tiny/tt.py` + `.trellis/tiny/ttlib/`) and global self-contained installs (`~/.tiny-trellis/tt.py` + `~/.tiny-trellis/ttlib/`) keep their flat layout for backward compatibility, while `src/ttlib/launcher.py` discovers checkouts under `cwd/src/` first (falling back to `cwd/`).
4. **Never hand-edit self-hosted copies**: `.trellis/tiny/`, `.claude/`, `.codex/agents/`, and `.agents/skills/` in this repository are installed by `tt init` / `tt update`; edit source under `src/ttlib/` and sync via `python3 src/tt.py update`.
