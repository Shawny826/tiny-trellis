# Upstream watch round 1 — mini-trellis v0.4.1–v0.4.6

Evaluated on 2026-12-10 against tiny-trellis's goals of low context cost, reliable spec discovery, and compatible migration. The verdicts are recommendations for this round. The paths name the likely tt implementation or tests for each item if taken up.

`git ls-remote --tags --refs` returned exactly the 149 Trellis tag names in the baseline. Trellis has published no tag beyond that baseline. The two release commits are dated **2026-09-11 UTC** (2026-09-12 in UTC+8). [v0.6.17 release commit](https://github.com/mindfold-ai/Trellis/commit/833a5846d18ad7a5ccd8c41c876d89cc936f5fd9) · [v0.7.0-beta.4 release commit](https://github.com/mindfold-ai/Trellis/commit/be9e19b269c25cb2787489eb81062bf96619442c)

Mini-trellis returned 22 tags. This round covers the six stable tags that follow the previous baseline through `v0.4.0`. The baseline advances by those six tag names. `v0.5.0-rc.1` stays unseen for the first workflow dispatch. [Changelog at v0.4.6](https://github.com/Tiger-zzZ/mini-trellis/blob/d8f433c3bd3f9aef9e452ad53d58a9bdc5aa37bd/CHANGELOG.md)

## v0.4.1

| Change | Verdict | Reason and tt files |
| --- | --- | --- |
| Antigravity project memory, shared skills, `SessionStart`, plus install and refresh flags | reject | tt already installs the shared skills and registers startup through `tt init --antigravity` and `tt update`. Existing implementation in `src/ttlib/install.py` and `src/ttlib/hookconfig.py`. |
| Resolve the startup project with and without `cwd`, preserving unrelated hook groups on refresh and uninstall | reject | tt already resolves `cwd` or `workspacePaths` and changes only its own Antigravity hook group. Existing implementation in `src/ttlib/cli.py` and `src/ttlib/hookconfig.py`, exercised by `tests/test_ux_and_platforms.py`. |
| Migrate hash-matched Trellis Antigravity workflows and skills while retaining edits and knowledge | watch | tt reports Trellis assets outside its recognized migration paths and leaves them in place. It preserves project knowledge. Compare the per-file hash rule if Antigravity migration is requested, especially for shared skills with local edits. Candidates are `src/ttlib/upstream.py`, `src/ttlib/migrate.py`, and `tests/test_migrate.py`. |

[Release notes](https://github.com/Tiger-zzZ/mini-trellis/blob/bc67f24fddbd15cef9981328a3bc9f03665f7fd5/docs/releases/v0.4.1.md)

## v0.4.2

| Change | Verdict | Reason and tt files |
| --- | --- | --- |
| Factory Droid skills, startup, conversation retrieval, separate history IDs after rewind in Droid 1.17.0, and migration in the active hook configuration that preserves custom handlers and JSONC comments | watch | A Droid adapter needs real host evidence before tt expands native platform support. The generic layer supplies the current starting point. Candidate integration files are `src/ttlib/install.py`, `src/ttlib/hookconfig.py`, `src/ttlib/migrate.py`, and `tests/test_ux_and_platforms.py`. |
| Cursor migration removes known registrations including missing scripts, preserves custom and existing managed settings, and leaves one startup registration after repeated migration | watch | Native Cursor migration is outside the current platform set. The same missing-script issue is actionable for tt's Claude Code and Codex migration in v0.4.6. Cursor-specific work would touch `src/ttlib/upstream.py`, `src/ttlib/migrate.py`, and `tests/test_migrate.py`. |
| Cursor uses the host project for startup and checks the actual registered command in doctor | watch | Useful evidence for a future Cursor adapter. tt already takes the startup project from the hook payload on supported hosts. Candidate files are `src/ttlib/cli.py`, `src/ttlib/turn.py`, and `tests/test_ux_and_platforms.py`. |
| Stop journal recording before writes when the supplied content file cannot be read | reject | tt has no content-file recording option. Its existing finish invariant runs checks and verification before append. Relevant code and tests are `src/ttlib/finish.py`, `src/ttlib/journal.py`, and `tests/test_workflow.py`. |
| Find unsegmented Chinese rule text ahead of matching TODO titles and show current and superseded passages from a long document within the read budget | watch | These are good retrieval fixtures if tt adds ranked search. Explicit spec links and on-demand reads are the current path. An evaluation would start with `src/ttlib/assets/agents-block.md` and `tests/test_workflow.py`. |

[Release notes](https://github.com/Tiger-zzZ/mini-trellis/blob/0f37e0f2115da85e7bdcdbaebeea038a8080bae8/docs/releases/v0.4.2.md)

## v0.4.3

| Change | Verdict | Reason and tt files |
| --- | --- | --- |
| Short knowledge catalog with reading cues and complete entries within the host's startup context budget | watch | tt already maintains `.trellis/spec/index.md` and asks agents to read it on demand. Compare entry completeness and token cost before adding startup injection. Candidate files are `src/ttlib/turn.py`, `src/ttlib/assets/agents-block.md`, `src/ttlib/assets/spec-index.md`, and `tests/test_workflow.py`. |
| Charge discovery limits only to eligible documents, directories and symlinks, and continue reachable branches after the depth limit with a coverage notice | watch | Relevant if explicit indexing grows into document discovery. Current explicit links avoid a recursive scan. Evaluation would start with `src/ttlib/assets/spec-index.md` and `tests/test_workflow.py`. |
| Score Chinese phrases and spaced keywords consistently and preserve English identifiers in mixed queries | watch | A useful multilingual test for any later ranked search. Current spec lookup follows paths from the index. Starting points are `src/ttlib/assets/agents-block.md` and `tests/test_workflow.py`. |
| Recall defaults to project docs, with explicit history and combined modes, and the upgrade preserves custom guidance while updating the default | reject | tt has no recall CLI or host-history API. Projects can use their agents' existing search with tt's spec index. An equivalent product feature would expand `src/ttlib/cli.py`, `src/ttlib/assets/agents-block.md`, and the CLI tests. |

[Release notes](https://github.com/Tiger-zzZ/mini-trellis/blob/7087ca434a5847ed668edde061af55da4f28c5b8/docs/releases/v0.4.3.md)

## v0.4.4

| Change | Verdict | Reason and tt files |
| --- | --- | --- |
| Trae IDE remember, session-insight and update-spec skills, project startup and install/refresh switches, with project trust and explicit hook enablement | watch | A native Trae adapter needs a user and verified host startup behavior. Upstream uses saved project documents for Trae recall. Candidate files are `src/ttlib/install.py`, `src/ttlib/hookconfig.py`, `src/ttlib/skills.py`, and `tests/test_ux_and_platforms.py`. |
| Trae diagnostics distinguish registered and observed startup hooks, and uninstall preserves user hooks and skills | watch | This is a useful acceptance test for a native adapter. tt already keeps unrelated settings and managed-file changes within its existing ownership rules. Candidate files are `src/ttlib/turn.py`, `src/ttlib/install.py`, `src/ttlib/ownership.py`, and `tests/test_ux_and_platforms.py`. |
| Trae keeps its own startup identity and workspace under an outer agent and emits one startup entry if an imported Claude hook overlaps | watch | Check a native adapter with nested launches and imported hooks before enabling automatic startup. tt's current hook resolution already takes the host payload. Candidate files are `src/ttlib/cli.py`, `src/ttlib/hookconfig.py`, and `tests/test_ux_and_platforms.py`. |
| Trae migration replaces legacy registrations and retires only unchanged manifest-owned files, preserving same-prefix custom commands/skills, edited templates, attachments, knowledge, and configuration. Missing manifests preserve files, and edits after confirmation stop migration | watch | Valuable migration safety cases, also related to v0.4.1. tt already reports unknown platform assets, requires a valid manifest, and archives the contents of files it retires. A hash- and confirmation-aware extension would touch `src/ttlib/upstream.py`, `src/ttlib/migrate.py`, `src/ttlib/install.py`, and `tests/test_migrate.py`. |
| Cursor startup uses its own project even under another agent's environment | watch | Cross-project leakage is a good native-platform fixture. Cursor currently uses tt's generic layer. Candidate files are `src/ttlib/cli.py`, `src/ttlib/hookconfig.py`, and `tests/test_ux_and_platforms.py`. |
| Antigravity local history search, reading, and context retrieval for child and multi-workspace sessions | reject | Native history indexing expands beyond tt's project specs and explicit cross-session tasks. The affected surfaces would be `src/ttlib/cli.py`, `src/ttlib/turn.py`, and `src/ttlib/assets/skills/tt-continue/SKILL.md`. |
| Antigravity delivers one handoff for each compact checkpoint via `PreInvocation`, independent of journal recording, keyed by the native session ID even when nested | watch | This could help active tasks survive compaction. Verify event payloads and repeated delivery on the supported CLI before adding a hook. Upstream documents `hookEventName` from CLI 1.5.4. Candidates are `src/ttlib/hookconfig.py`, `src/ttlib/turn.py`, and `tests/test_ux_and_platforms.py`. |
| Adding Antigravity to older projects updates shared helpers, and refresh or uninstall preserves legacy launcher configuration | reject | tt already refreshes managed helpers during incremental init and preserves other hook groups. Its installed runtime has different ownership from mini-trellis launchers. Existing files are `src/ttlib/install.py`, `src/ttlib/ownership.py`, `src/ttlib/hookconfig.py`, and `tests/test_ux_and_platforms.py`. |

[Release notes](https://github.com/Tiger-zzZ/mini-trellis/blob/c29e197f3a630d2fc9f16b0cfc73b497dd7642c5/docs/releases/v0.4.4.md)

## v0.4.5

| Change | Verdict | Reason and tt files |
| --- | --- | --- |
| Remember updates the owning topic in place and returns its link | reject | tt already asks agents to update the owning spec in place and link the supporting research. An extra command would overlap with `src/ttlib/assets/skills/tt-record/SKILL.md`. |
| Keep ordinary progress and verification in plans or reports, with optional journal entries for explicit requests, milestones, and handoffs | reject | tt's automatic per-verified-turn journal is part of its cross-session handoff and snapshot design. Changing its write policy would touch `src/ttlib/finish.py`, `src/ttlib/journal.py`, and `src/ttlib/assets/skills/tt-continue/SKILL.md`. |
| Reuse an existing journal entry for the same handoff | reject | tt records separately verified changes and skips finish when the snapshot is unchanged. Mutating an earlier entry would change the journal model in `src/ttlib/finish.py`, `src/ttlib/journal.py`, and `tests/test_workflow.py`. |
| Reuse the research topic for the same question, keep decision-relevant evidence, and preserve the conclusion, conditions, reasons, and links when a rule changes | reject | This matches the existing `tt-record` split between the current rule and supporting research. The relevant files are `src/ttlib/assets/skills/tt-record/SKILL.md` and `.trellis/spec/index.md`. |

[Release notes](https://github.com/Tiger-zzZ/mini-trellis/blob/962c248d584fa265478cc3ec6d5e0319fd6f85e0/docs/releases/v0.4.5.md)

## v0.4.6

| Change | Verdict | Reason and tt files |
| --- | --- | --- |
| Align script removal, stale registration detection, and configuration cleanup for Claude Code, Codex and CodeBuddy, including hooks with scripts already missing | adopt | tt passes only scripts it will move to hook cleanup, so a confirmed legacy hook whose script is already missing can survive migration. Use verified ownership in the existing Claude Code and Codex migration. CodeBuddy would need its own platform decision. Candidate files are `src/ttlib/migrate.py`, `src/ttlib/upstream.py`, `tests/test_migrate.py`, and `docs/design.md`. |
| Recognize ordinary script arguments, preserve combined shell commands for review, and avoid matches on path mentions in environment values or unrelated commands | adopt | tt's `_command_kind` compares the first and last tokens. It misses legacy script invocations with trailing arguments and lacks a test distinguishing shell composition from a direct invocation. Keep ambiguous commands for manual review. Candidate files are `src/ttlib/upstream.py`, `src/ttlib/migrate.py`, `tests/test_migrate.py`, and `docs/design.md`. |

[Release notes and repair procedure](https://github.com/Tiger-zzZ/mini-trellis/blob/d8f433c3bd3f9aef9e452ad53d58a9bdc5aa37bd/docs/releases/v0.4.6.md)

## Maintainer decision and follow-ups

On 2026-12-11, the maintainer selected both v0.4.6 items and assigned them to the original Claude Code session as separate follow-up changes. Claude Code will present one implementation plan covering both changes and wait for explicit maintainer approval before implementation.

1. **Clean up registrations for missing legacy hook scripts.** For Claude Code and Codex migrations, use verified Trellis ownership to identify registrations whose scripts are already missing. Verify that migration reports and removes the owned stale entries and preserves unrelated registrations, including user hooks whose files are also missing. Candidate files include `src/ttlib/migrate.py`, `src/ttlib/upstream.py`, and `tests/test_migrate.py`.
2. **Recognize direct legacy hook calls with script arguments.** Identify owned direct Python script invocations with ordinary arguments. Verify that combined shell commands remain intact for manual review and that path mentions in unrelated commands and environment values leave user configuration intact. Candidate files include `src/ttlib/upstream.py`, `src/ttlib/migrate.py`, and `tests/test_migrate.py`.
