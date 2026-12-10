# Skill authoring

1. In each source `SKILL.md`, use only `name` and `description` in the frontmatter and match `name` to its directory so each platform can install the same source. [Example skill](../../src/ttlib/assets/skills/tt-bootstrap/SKILL.md) · [Frontmatter test](../../tests/test_skills.py#L24)
2. When adding or renaming a skill, mention it in the managed `AGENTS.md` block so agents can discover every installed skill there. [Managed block](../../src/ttlib/assets/agents-block.md) · [Coverage test](../../tests/test_skills.py#L44)
3. Register skills that require an explicit user request in `USER_ONLY` so the installer can express the restriction for each platform. Claude Code and DeepSeek Harness receive `disable-model-invocation: true` in the installed frontmatter, and Codex receives `allow_implicit_invocation: false` in `agents/openai.yaml`. [Policy generation](../../src/ttlib/skills.py#L17) · [Platform installation tests](../../tests/test_skills.py#L50)
