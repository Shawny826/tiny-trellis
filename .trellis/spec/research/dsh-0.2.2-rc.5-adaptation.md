# DeepSeek Harness `0.2.2-rc.5` adaptation research (2026-12-09)

Verified against `deepseek-ai/deepseek-harness` tag `dsh-v0.2.2-rc.5` (commit `9c2670d3bce5275e0d1610272958121af87787bb`).

## Verified platform facts

1. **Workspace instructions (`@deepseek-ai/dsh-agent-instructions`)**:
   - Enabled by default in `dsh-base` and all Web/Desktop presets (`maxBytes: 65536` per chain, user-global and project chains budgeted separately).
   - Discovers `AGENTS.md`, `CLAUDE.md`, `AGENTS.local.md`, and `CLAUDE.local.md` from `.git` root to `cwd`; `@path` imports are not expanded.
   - Re-injects the baseline automatically on `agent/pre-step` when compaction shadows the prior baseline node (`visibleBaselineSource`).
2. **Skills (`@deepseek-ai/dsh-skill-filesystem` + `@deepseek-ai/dsh-tool-skill`)**:
   - Scans `<projectRoot>/.dsh/skills` (rank 100) before `<projectRoot>/.agents/skills` (rank 200), followed by custom and user roots (`$DSH_HOME/skills`, `$DSH_AGENTS_HOME/skills`).
   - Parses exact kebab-case frontmatter keys `disable-model-invocation` and `user-invocable` (both default to allowing invocation; `disable-model-invocation: true` keeps user-only skills out of the model `<system-reminder>` catalog while leaving them user-invocable via `/`).
   - Default `catalogDescriptionMaxLength` in `dsh-tool-skill` is `500` characters.
3. **Subagents (`@deepseek-ai/dsh-subagent` + `@deepseek-ai/dsh-tool-subagent`)**:
   - `dsh-base` and Web/Desktop `standard` preset mount the `subagent` tool (`provider: spawn`, fresh context with `inheritsParentContext: false`).
   - No static `.dsh/agents/*.md` definition loader exists; `tt-review` spawns a fresh read-only subagent with `.trellis/tiny/ttlib/assets/reviewer.md`.
   - Subagent sessions set `session.header.origin === 'subagent'` and `delegationDepth >= 1`.
4. **Hooks vs native Cordis plugins**:
   - `0.2.2-rc.5` has no project-local `.dsh/hooks.json` auto-discovery.
   - Experimental `@deepseek-ai/dsh-hooks-claude-code` and `@deepseek-ai/dsh-hooks-codex` are omitted from runtime CLI dependencies (`devDependencies` only), load only a single process-wide `configPath`, hardcode `stop_hook_active: false`, fire on subagents too, and do not fire on compaction (`SessionStartSource` `'compact'` has no emitter yet).
   - Native Cordis bundles (`package.json` with `dsh.bundle.patch`, `engines.dsh`, `icon`, `exports` for `.`, `./locale/*.json`, `./icon`) need zero external npm dependencies, work across all profiles (`web`, `desktop`, `headless`, `acp`, `sdk`), and hook directly into `agent/created`, `agent/pre-step` (checking `agent.session.deriveMessages()` to detect compaction), and `agent/turn-stopping` (calling `agent.steer(...)` on blocking exit 2 with per-`(agent.id, turn)` `stop_hook_active` tracking).
   - Injected `user/message` notices with `source: { kind: 'tiny-trellis', form: 'notice', summary }` (`summary` <= 120 chars) render in `ui-chat` (`ContextBody.tsx`, `event-projection.ts`) as compact one-line collapsed notices labeled `tiny-trellis`.
5. **Non-invasive registration**:
   - Desktop exclusively owns `$DSH_HOME/profiles/desktop` while running, and `$DSH_HOME/cordis.patch.yml` accepts arbitrary YAML with `!!js` expressions (not cleared by Desktop fatal recovery).
   - Therefore `tt` keeps `$DSH_HOME` read-only (detecting bundle entries in `$DSH_HOME/profiles/*/package.json` `dsh.profile.bundles` and non-comment references in `cordis.patch.yml`), mirrors `@tiny-trellis/dsh-plugin` to `~/.tiny-trellis/dsh-plugin/` during `tt install`, and prints explicit UI/CLI/`--patch` registration steps.
