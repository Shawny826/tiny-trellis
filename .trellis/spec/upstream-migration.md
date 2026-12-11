# Upstream migration

Rules for how `tt init` migrates an upstream Trellis installation's hook registrations. The full design is `docs/design.md` §7.6; the decisions, rejected options, and known limitations are in [the follow-up task](../tasks/2026-12-11-migration-hook-cleanup-follow-ups-from-mini-trellis-v0-4-6.md#decisions).

1. **Ownership comes only from the upstream manifest.** A script is Trellis-owned when `.trellis/.template-hashes.json` lists it within the scope the migration archives (content prefixes minus kept prefixes), whether or not the file still exists. Never infer ownership from a file name, and stop the migration on a non-canonical manifest entry, because a guess can remove a user's hook. [Scope and owned set](../../src/ttlib/upstream.py#L72) · [Manifest validation](../../src/ttlib/upstream.py#L49) · [Missing-script test](../../tests/test_migrate.py#L210)
2. **A script path is owned only when it resolves to the exact project-relative manifest path.** Accept relative paths with an optional `./`, the `$CLAUDE_PROJECT_DIR` forms, and absolute paths inside the project root. Compare case-insensitively on Windows through `path_key`. Never match by suffix, because `tools/.claude/hooks/x.py` is not `.claude/hooks/x.py`. [Resolution](../../src/ttlib/hookcommand.py#L82) · [Path matrix test](../../tests/test_migrate.py#L300)
3. **Classify each hook three ways, and never stop the migration over an ambiguous one.**
   - **Remove** only a direct call: no shell composition, then a Python interpreter, its options, the owned script, and any arguments. Claude's exec form (`command` + `args`) is judged without a shell.
   - **Keep verbatim and list under "Kept for manual review"** any other hook that mentions an owned path.
   - **Leave alone** everything else.
   
   The maintainer chose a listed stale hook over a deleted user hook (2026-12-11). [Classifier](../../src/ttlib/hookcommand.py#L259) · [Direct-call tests](../../tests/test_upstream_hooks.py#L152) · [Review tests](../../tests/test_upstream_hooks.py#L192)
4. **Handle `statusLine` only in `.claude/settings.json`.** Codex has no such setting, so a `statusLine` key in `.codex/hooks.json` belongs to the user and stays untouched. [Scrubbing](../../src/ttlib/upstream.py#L128) · [Codex test](../../tests/test_migrate.py#L383)
5. **Read backslashes in hook commands by position.** Outside quotes:
   - before a Bash special character, a backslash is an escape;
   - in a word that starts with `X:\` or `\\`, backslashes are separators and the whole word is literal;
   - anywhere else, a backslash is a literal character.
   
   Every rule has a counterexample in the other shell, so a parser change must keep upstream's forms (`python3 .claude/hooks/<x>.py`, `python3 -X utf8 .codex/hooks/<x>.py`, `py -3 …`, `python …`) classified as direct calls. Other ambiguities go to known limitations rather than more special cases. [Pre-pass](../../src/ttlib/hookcommand.py#L127) · [Escape and Windows tests](../../tests/test_upstream_hooks.py#L95)
6. **Show commands on a single line in summaries, and record details verbatim.** `describe` lines and `MIGRATION.md` headings escape control characters and use a backtick fence longer than any backtick run in the command. Detail blocks keep the original JSON inside a long enough fence, so a hook's text can't rewrite the report's structure. [Formatting](../../src/ttlib/hookcommand.py#L33) · [Report test](../../tests/test_migrate.py#L477)
