# Project knowledge index

## Current specs

- [managed-files.md](managed-files.md) — how upgrades handle local edits, deleted files, and the managed block in `AGENTS.md`
- [platforms-and-ux.md](platforms-and-ux.md) — two-tier platform support, self-contained installation, `.runtime` self-healing, and `en`/`zh` human-facing UX
- [repo-layout.md](repo-layout.md) — repository `src/` + `bin/` layout, launcher line endings, and self-hosted copy boundaries
- [skill-authoring.md](skill-authoring.md) — source frontmatter, managed-block coverage, and invocation policy when adding or renaming skills
- [testing.md](testing.md) — temporary Git repositories, installed CLI entry points, and the unittest matrix for end-to-end tests
- [upstream-migration.md](upstream-migration.md) — hook ownership, direct-call vs manual-review classification, and backslash rules when changing the upstream Trellis migration
- [upstream-watch.md](upstream-watch.md) — evaluate release reminders, record follow-ups, and advance the tag baseline
- [workflow-recording.md](workflow-recording.md) — content snapshots, checks, verification, and journal order when changing `finish` or status reporting

## Research notes

- [Antigravity SessionStart metadata](research/antigravity-session-start-metadata.md) — the hook payload and reproduction for the Antigravity 1.5.20 metadata failure
- [DeepSeek Harness 0.2.2-rc.5 adaptation](research/dsh-0.2.2-rc.5-adaptation.md) — version-specific evidence for skill discovery, plugin registration, and lifecycle hooks
- [Upstream watch round 1](research/upstream-watch-round-1.md) — mini-trellis v0.4.1–v0.4.6 evaluation and Trellis baseline verification
