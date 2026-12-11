"""Migration from an upstream Trellis installation, end to end.

The fixture follows upstream's templates: hook commands of the form
`<python> <script>`, the TRELLIS:START/END block in AGENTS.md, and a version 2
manifest in .trellis/.template-hashes.json.
"""
import contextlib
import io
import json
import os
import unittest
from unittest import mock

from support import SOURCE_SCRIPT, RepoTestCase
from ttlib.i18n import set_lang
from ttlib.install import InitOptions, init

CONTENT_FILES = {
    ".trellis/workflow.md": "# Workflow\n",
    ".trellis/scripts/task.py": "print('task')\n",
    ".trellis/config.yaml": "session_auto_commit: true\n",
    ".claude/hooks/session-start.py": "print('start')\n",
    ".claude/hooks/inject-workflow-state.py": "print('state')\n",
    ".claude/hooks/statusline.py": "print('status')\n",
    ".claude/agents/trellis-check.md": "---\nname: trellis-check\n---\n",
    ".claude/commands/trellis/start.md": "start\n",
    ".claude/skills/trellis-brainstorm/SKILL.md": "brainstorm\n",
    ".codex/hooks/inject-workflow-state.py": "print('codex state')\n",
    ".codex/agents/trellis-check.toml": 'name = "trellis-check"\n',
    ".agents/skills/trellis-check/SKILL.md": "check\n",
}
USER_HOOK = {"type": "command", "command": "echo see .claude/hooks/session-start.py for details"}
CLAUDE_SETTINGS = {
    "env": {"CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR": "1"},
    "statusLine": {"type": "command", "command": "python3 .claude/hooks/statusline.py"},
    "hooks": {
        "SessionStart": [{"matcher": "startup", "hooks": [
            {"type": "command", "command": "python3 .claude/hooks/session-start.py"}]}],
        "UserPromptSubmit": [{"hooks": [
            {"type": "command", "command": "python3 .claude/hooks/inject-workflow-state.py"},
            USER_HOOK]}],
    },
}
CODEX_HOOKS = {"hooks": {"UserPromptSubmit": [{"hooks": [
    {"type": "command", "command": "python3 -X utf8 .codex/hooks/inject-workflow-state.py"}]}],
    "Stop": [{"hooks": [{"type": "command", "command": "my-own-hook"}]}]}}
CODEX_CONFIG = 'project_doc_fallback_filenames = ["AGENTS.md"]\n\n[agents]\nmax_depth = 1\n'
AGENTS_MD = ("# Team rules\nuse tabs\n\n<!-- TRELLIS:START -->\n# Trellis Instructions\n"
             "upstream text\n<!-- TRELLIS:END -->\n")
USER_DATA = {
    ".trellis/spec/backend/index.md": "# Backend\n",
    ".trellis/tasks/08-06-retry/task.json": json.dumps(
        {"title": "Retry policy", "status": "in_progress", "createdAt": "2026-08-06"}),
    ".trellis/tasks/08-06-retry/prd.md": "# PRD\n",
    ".trellis/tasks/archive/2026-06/04-20-plugins/task.json": json.dumps(
        {"name": "plugins", "status": "completed"}),
    ".trellis/workspace/taosu/journal-1.md": "# Journal\n",
}


class MigrationTestCase(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.build_upstream()
        self.commit("upstream trellis")

    def build_upstream(self, extra_manifest=()):
        for path, text in {**CONTENT_FILES, **USER_DATA}.items():
            self.write(path, text)
        self.write(".claude/settings.json", json.dumps(CLAUDE_SETTINGS, indent=2))
        self.write(".codex/hooks.json", json.dumps(CODEX_HOOKS, indent=2))
        self.write(".codex/config.toml", CODEX_CONFIG)
        self.write("AGENTS.md", AGENTS_MD)
        self.write(".trellis/.version", "0.7.0\n")
        self.write(".trellis/.gitignore", ".agents/\n.runtime/\n*.tmp\n")
        listed = [*CONTENT_FILES, ".claude/settings.json", ".codex/hooks.json",
                  ".codex/config.toml", "AGENTS.md", *extra_manifest]
        manifest = {"__version": 2, "hashes": {path: "0" * 64 for path in listed}}
        self.write(".trellis/.template-hashes.json", json.dumps(manifest))

    def migrate(self, *extra):
        return self.tt("init", "--claude", "--codex", "--migrate", *extra, script=SOURCE_SCRIPT)

    def archive(self):
        folders = list((self.root / ".trellis/archive").glob("upstream-*"))
        self.assertEqual(len(folders), 1)
        return folders[0]


class MigrateTest(MigrationTestCase):
    def test_moves_upstream_files_into_the_archive(self):
        self.assert_ok(self.migrate())
        archive = self.archive()
        for path, text in CONTENT_FILES.items():
            self.assertFalse((self.root / path).exists(), path)
            self.assertEqual((archive / path).read_text(encoding="utf-8"), text)
        for path in (".trellis/.template-hashes.json", ".trellis/.version"):
            self.assertTrue((archive / path).is_file(), path)

    def test_leaves_user_data_alone(self):
        self.assert_ok(self.migrate())
        for path, text in USER_DATA.items():
            self.assertEqual(self.read(path), text, path)
        self.assertEqual(self.read(".codex/config.toml"), CODEX_CONFIG)

    def test_removes_only_upstream_hooks(self):
        self.assert_ok(self.migrate())
        settings = json.loads(self.read(".claude/settings.json"))
        self.assertEqual(settings["env"], CLAUDE_SETTINGS["env"])
        self.assertNotIn("statusLine", settings)
        self.assertEqual(settings["hooks"], {"UserPromptSubmit": [{"hooks": [USER_HOOK]}]})
        codex = json.loads(self.read(".codex/hooks.json"))["hooks"]
        self.assertNotIn("UserPromptSubmit", codex)
        self.assertEqual(codex["Stop"][0]["hooks"][0]["command"], "my-own-hook")

    def test_replaces_the_agents_block(self):
        self.assert_ok(self.migrate())
        agents = self.read("AGENTS.md")
        self.assertTrue(agents.startswith("# Team rules\nuse tabs\n\n<!-- tiny-trellis:begin"))
        self.assertNotIn("TRELLIS:START", agents)
        self.assertNotIn("upstream text", agents)

    def test_records_everything_removed(self):
        self.assert_ok(self.migrate())
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        self.assertIn("- .claude/hooks/session-start.py", report)
        self.assertIn("python3 .claude/hooks/session-start.py", report)
        self.assertIn("python3 -X utf8 .codex/hooks/inject-workflow-state.py", report)
        self.assertIn("the Trellis status line from .claude/settings.json", report)
        self.assertIn("upstream text", report)
        self.assertIn(".codex/config.toml was left as is", report)
        self.assertIn("## Kept for manual review", report)
        review_section = report.split("## Kept for manual review")[1].split("## Notes")[0]
        self.assertIn(USER_HOOK["command"], review_section)

    def test_indexes_old_tasks_and_specs(self):
        self.assert_ok(self.migrate())
        tasks = self.read(".trellis/spec/upstream-tasks.md")
        self.assertIn("- [Retry policy](../tasks/08-06-retry/prd.md) — in_progress — created "
                      "2026-08-06", tasks)
        self.assertIn("- [plugins](../tasks/archive/2026-06/04-20-plugins) — completed", tasks)
        index = self.read(".trellis/spec/index.md")
        self.assertIn("- [upstream-tasks.md](upstream-tasks.md)", index)
        self.assertIn("- [backend/index.md](backend/index.md)", index)

    def test_unreadable_task_json_is_listed_not_fatal(self):
        broken = '{"title": "Old", "dev_type": docs}'
        self.write(".trellis/tasks/archive/2026-01/01-00-old/task.json", broken)
        self.commit("an early-version task file")
        self.assert_ok(self.migrate())
        tasks = self.read(".trellis/spec/upstream-tasks.md")
        self.assertIn("- [01-00-old](../tasks/archive/2026-01/01-00-old) — task.json could not "
                      "be read (not valid JSON", tasks)
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        self.assertIn("1 upstream task.json file(s) could not be read", report)
        self.assertEqual(self.read(".trellis/tasks/archive/2026-01/01-00-old/task.json"), broken)

    def test_archived_files_are_not_ignored_by_git(self):
        self.assert_ok(self.migrate())
        untracked = self.git("status", "--porcelain", "--untracked-files=all")
        self.assertIn(".agents/skills/trellis-check/SKILL.md", untracked)
        self.assertIn(".trellis/archive/", untracked)

    def test_status_is_clean_right_after_migrating(self):
        self.assert_ok(self.migrate())
        self.assertNotIn("not recorded", self.hook("status").stdout)
        self.commit("migrate")
        self.assertIn("Everything is already up to date.", self.install().stdout)

    def test_unlisted_trellis_files_are_reported_and_left_in_place(self):
        self.write(".claude/skills/trellis-old/SKILL.md", "old skill\n")
        self.write(".claude/skills/my-skill/SKILL.md", "mentions .trellis/scripts/task.py\n")
        self.commit("files from an older upstream version")
        completed = self.migrate()
        self.assert_ok(completed)
        self.assertIn("1 file(s) named trellis* are not in the upstream manifest", completed.stdout)
        self.assertEqual(self.read(".claude/skills/trellis-old/SKILL.md"), "old skill\n")
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        self.assertIn("- .claude/skills/trellis-old/SKILL.md", report)
        self.assertNotIn("my-skill", report)

    def test_other_platforms_are_left_in_place_and_reported(self):
        cursor_hook, cursor_config = ".cursor/hooks/session-start.py", ".cursor/hooks.json"
        self.write(cursor_hook, "print('cursor')\n")
        self.write(cursor_config, '{"hooks": {}}\n')
        self.build_upstream(extra_manifest=[cursor_hook, cursor_config])
        self.commit("cursor too")
        dry_run = self.migrate("--dry-run")
        self.assert_ok(dry_run)
        self.assertIn("2 file(s) in the upstream manifest are not handled", dry_run.stdout)
        self.assertIn(cursor_hook, dry_run.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assert_ok(self.migrate())
        self.assertEqual(self.read(cursor_hook), "print('cursor')\n")
        self.assertEqual(self.read(cursor_config), '{"hooks": {}}\n')
        self.assertFalse((self.root / ".trellis/workflow.md").exists())
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        self.assertIn("## Not handled, left in place", report)
        self.assertIn(f"- {cursor_hook}", report)
        self.assertIn(f"- {cursor_config}", report)
        self.assertNotIn(f"- {cursor_hook}", report.split("## Moved into this folder")[1]
                         .split("## Removed from shared files")[0])

    def test_block_at_the_top_leaves_no_blank_first_line(self):
        self.write("AGENTS.md", "<!-- TRELLIS:START -->\nupstream\n<!-- TRELLIS:END -->\n\n# Ours\n")
        self.commit("block first")
        self.assert_ok(self.migrate())
        self.assertTrue(self.read("AGENTS.md").startswith("# Ours\n"))

    def test_removes_missing_owned_hooks_and_keeps_missing_user_hook(self):
        missing_claude = {"type": "command", "command": "python3 .claude/hooks/old-session.py"}
        missing_codex = {"type": "command", "command": "python3 -X utf8 .codex/hooks/old-state.py"}
        user_missing = {"type": "command", "command": "python3 .claude/hooks/my-own-missing.py",
                        "timeout": 15}
        self.build_upstream(extra_manifest=[".claude/hooks/old-session.py",
                                            ".codex/hooks/old-state.py"])
        (self.root / ".claude/hooks/statusline.py").unlink()
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["SessionStart"] = [{"matcher": "startup", "hooks": [
            {"type": "command", "command": "python3 .claude/hooks/session-start.py"},
            missing_claude,
            user_missing,
        ]}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        codex_cfg = json.loads(json.dumps(CODEX_HOOKS))
        codex_cfg["hooks"]["UserPromptSubmit"][0]["hooks"].append(missing_codex)
        self.write(".codex/hooks.json", json.dumps(codex_cfg, indent=2))
        self.commit("missing owned and user hook scripts")

        claude_summary = ("the SessionStart hook `python3 .claude/hooks/old-session.py` "
                          "from .claude/settings.json (script already missing)")
        codex_summary = ("the UserPromptSubmit hook `python3 -X utf8 .codex/hooks/old-state.py` "
                         "from .codex/hooks.json (script already missing)")
        status_summary = ("the Trellis status line from .claude/settings.json "
                          "(script already missing)")

        dry_run = self.migrate("--dry-run")
        self.assert_ok(dry_run)
        self.assertIn(f"would migrate: remove {claude_summary}", dry_run.stdout)
        self.assertIn(f"would migrate: remove {codex_summary}", dry_run.stdout)
        self.assertIn(f"would migrate: remove {status_summary}", dry_run.stdout)
        self.assertNotIn("my-own-missing.py", dry_run.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

        completed = self.migrate()
        self.assert_ok(completed)
        self.assertIn(f"migrate: remove {claude_summary}", completed.stdout)
        self.assertIn(f"migrate: remove {codex_summary}", completed.stdout)
        self.assertIn(f"migrate: remove {status_summary}", completed.stdout)

        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertNotIn("statusLine", new_settings)
        self.assertEqual(new_settings["hooks"]["SessionStart"],
                         [{"matcher": "startup", "hooks": [user_missing]}])
        self.assertEqual(new_settings["hooks"]["UserPromptSubmit"], [{"hooks": [USER_HOOK]}])
        new_codex = json.loads(self.read(".codex/hooks.json"))["hooks"]
        self.assertNotIn("UserPromptSubmit", new_codex)
        self.assertEqual(new_codex["Stop"][0]["hooks"][0]["command"], "my-own-hook")

        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        self.assertIn(f"### {claude_summary}", report)
        self.assertIn(json.dumps({"event": "SessionStart", "matcher": "startup",
                                  "handler": missing_claude}, indent=2), report)
        self.assertIn(f"### {codex_summary}", report)
        self.assertIn(json.dumps({"event": "UserPromptSubmit", "matcher": None,
                                  "handler": missing_codex}, indent=2), report)
        self.assertIn(f"### {status_summary}", report)
        self.assertIn(json.dumps({"statusLine": CLAUDE_SETTINGS["statusLine"]}, indent=2), report)
        self.assertIn("### the SessionStart hook `python3 .claude/hooks/session-start.py` "
                      "from .claude/settings.json\n", report)
        self.assertNotIn("my-own-missing.py", report)

    def test_missing_out_of_scope_manifest_paths_are_not_owned(self):
        self.build_upstream(extra_manifest=[".cursor/hooks/old.py",
                                            ".trellis/spec/helper.py",
                                            ".trellis/tiny/tt.py"])
        (self.root / ".claude/hooks/statusline.py").unlink()
        manifest = json.loads(self.read(".trellis/.template-hashes.json"))
        manifest["hashes"].pop(".claude/hooks/statusline.py")
        self.write(".trellis/.template-hashes.json", json.dumps(manifest))
        out_of_scope = [
            {"type": "command", "command": "python3 .cursor/hooks/old.py"},
            {"type": "command", "command": "python3 .trellis/spec/helper.py"},
            {"type": "command", "command": "python3 .trellis/tiny/tt.py"},
        ]
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["Stop"] = [{"hooks": out_of_scope}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("missing out-of-scope manifest paths and unlisted statusline")

        self.assert_ok(self.migrate())
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertEqual(new_settings["hooks"]["Stop"], [{"hooks": out_of_scope}])
        self.assertEqual(new_settings["statusLine"], CLAUDE_SETTINGS["statusLine"])
        removed_section = ((self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
                           .split("## Removed from shared files")[1].split("## Notes")[0])
        for name in ("old.py", "helper.py", "tt.py", "statusline.py"):
            self.assertNotIn(name, removed_section)

    def test_missing_owned_script_path_matching(self):
        self.build_upstream(extra_manifest=[".claude/hooks/old.py"])
        root_posix = self.root.as_posix()
        other_posix = (self.root.parent / f"{self.root.name}-other").as_posix()
        removed_cmds = [
            "python3 .claude/hooks/old.py",
            "python3 ./.claude/hooks/old.py",
            'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/old.py"',
            'python3 "${CLAUDE_PROJECT_DIR}/.claude/hooks/old.py"',
            r'python3 "%CLAUDE_PROJECT_DIR%\.claude\hooks\old.py"',
            f'python3 "{root_posix}/.claude/hooks/old.py"',
        ]
        kept_hooks = [
            {"type": "command", "command": "python3 .trellis/spec/demo/.claude/hooks/old.py"},
            {"type": "command", "command": "python3 tools/.claude/hooks/old.py"},
            {"type": "command", "command": f'python3 "{other_posix}/.claude/hooks/old.py"'},
            {"type": "command", "command": 'python3 "$HOME/.claude/hooks/old.py"'},
            {"type": "command", "command": "python3 ~/.claude/hooks/old.py"},
            {"type": "command", "command": "python3 .claude/hooks/../hooks/old.py"},
        ]
        removed_hooks = [{"type": "command", "command": cmd} for cmd in removed_cmds]
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["Stop"] = [{"hooks": removed_hooks + kept_hooks}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("path matching for missing owned script")

        completed = self.migrate()
        self.assert_ok(completed)
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertEqual(new_settings["hooks"]["Stop"], [{"hooks": kept_hooks}])
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        removed_section = report.split("## Removed from shared files")[1].split("\n## ")[0]
        for hook in removed_hooks:
            summary = (f"the Stop hook `{hook['command']}` from .claude/settings.json "
                       "(script already missing)")
            self.assertIn(f"migrate: remove {summary}", completed.stdout)
            self.assertIn(f"### {summary}", removed_section)
            self.assertIn(json.dumps({"event": "Stop", "matcher": None, "handler": hook},
                                     indent=2), removed_section)
        for hook in kept_hooks:
            self.assertNotIn(hook["command"], removed_section)

    def test_missing_owned_non_default_statusline_is_removed(self):
        self.build_upstream(extra_manifest=[".claude/hooks/old-status.py"])
        custom_status = {"type": "command", "command": "python3 .claude/hooks/old-status.py"}
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["statusLine"] = custom_status
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("missing owned non-default statusLine")

        status_summary = ("the Trellis status line from .claude/settings.json "
                          "(script already missing)")
        dry_run = self.migrate("--dry-run")
        self.assert_ok(dry_run)
        self.assertIn(f"would migrate: remove {status_summary}", dry_run.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

        completed = self.migrate()
        self.assert_ok(completed)
        self.assertIn(f"migrate: remove {status_summary}", completed.stdout)
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertNotIn("statusLine", new_settings)
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        self.assertIn(f"### {status_summary}", report)
        self.assertIn(json.dumps({"statusLine": custom_status}, indent=2), report)

    def _assert_codex_statusline_kept(self, runner):
        self.build_upstream(extra_manifest=[".codex/hooks/review-old-status.py"])
        codex_status = {"type": "command",
                        "command": f"{runner} .codex/hooks/review-old-status.py"}
        codex_cfg = json.loads(json.dumps(CODEX_HOOKS))
        codex_cfg["statusLine"] = codex_status
        self.write(".codex/hooks.json", json.dumps(codex_cfg, indent=2))
        self.commit(f"codex statusLine with {runner}")

        completed = self.migrate()
        self.assert_ok(completed)
        new_codex = json.loads(self.read(".codex/hooks.json"))
        self.assertEqual(new_codex["statusLine"], codex_status)
        removed_section = ((self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
                           .split("## Removed from shared files")[1].split("## Notes")[0])
        self.assertNotIn("review-old-status.py", removed_section)

    def test_codex_top_level_statusline_with_python_is_left_untouched(self):
        self._assert_codex_statusline_kept("python3")

    def test_codex_top_level_statusline_with_bash_is_left_untouched(self):
        self._assert_codex_statusline_kept("bash")

    def test_ambiguous_hook_is_kept_for_manual_review(self):
        ambiguous = {"type": "command", "command": "bash .claude/hooks/session-start.py"}
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["Stop"] = [{"hooks": [ambiguous]}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("a hook of unclear origin")

        completed = self.migrate()
        self.assert_ok(completed)
        summary = "the Stop hook `bash .claude/hooks/session-start.py` in .claude/settings.json"
        self.assertIn(f"migrate: keep for manual review: {summary}", completed.stdout)
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertEqual(new_settings["hooks"]["Stop"], [{"hooks": [ambiguous]}])
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        review_section = report.split("## Kept for manual review")[1].split("## Notes")[0]
        self.assertIn(f"### {summary}", review_section)
        self.assertIn(json.dumps({"event": "Stop", "matcher": None, "handler": ambiguous},
                                 indent=2), review_section)

    def test_direct_calls_with_arguments_are_removed(self):
        claude_args = {"type": "command",
                       "command": "python3 .claude/hooks/session-start.py --source startup"}
        codex_args = {"type": "command",
                      "command": "python3 -X utf8 .codex/hooks/inject-workflow-state.py --flag"}
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["SessionStart"] = [{"matcher": "startup", "hooks": [claude_args]}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        codex_cfg = json.loads(json.dumps(CODEX_HOOKS))
        codex_cfg["hooks"]["UserPromptSubmit"] = [{"hooks": [codex_args]}]
        self.write(".codex/hooks.json", json.dumps(codex_cfg, indent=2))
        self.commit("direct calls with arguments")

        self.assert_ok(self.migrate())
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertNotIn("SessionStart", new_settings["hooks"])
        new_codex = json.loads(self.read(".codex/hooks.json"))["hooks"]
        self.assertNotIn("UserPromptSubmit", new_codex)
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        removed_section = report.split("## Removed from shared files")[1].split("\n## ")[0]
        self.assertIn(json.dumps({"event": "SessionStart", "matcher": "startup",
                                  "handler": claude_args}, indent=2), removed_section)
        self.assertIn(json.dumps({"event": "UserPromptSubmit", "matcher": None,
                                  "handler": codex_args}, indent=2), removed_section)

    def test_combined_and_mentioning_hooks_kept_for_review_and_dry_run(self):
        combined = {"type": "command",
                    "command": "python3 .claude/hooks/session-start.py && echo done"}
        env_mention = {"type": "command",
                       "command": "TRELLIS_HOOK=.claude/hooks/session-start.py my-runner"}
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["Stop"] = [{"hooks": [combined, env_mention]}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("combined and mentioning hooks")

        combined_summary = (f"the Stop hook `{combined['command']}` in .claude/settings.json")
        env_summary = (f"the Stop hook `{env_mention['command']}` in .claude/settings.json")
        user_summary = (f"the UserPromptSubmit hook `{USER_HOOK['command']}` "
                        "in .claude/settings.json")

        dry_run = self.migrate("--dry-run")
        self.assert_ok(dry_run)
        self.assertIn("would migrate: remove the SessionStart hook "
                      "`python3 .claude/hooks/session-start.py` from .claude/settings.json",
                      dry_run.stdout)
        self.assertIn(f"would migrate: keep for manual review: {combined_summary}", dry_run.stdout)
        self.assertIn(f"would migrate: keep for manual review: {env_summary}", dry_run.stdout)
        self.assertIn(f"would migrate: keep for manual review: {user_summary}", dry_run.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

        completed = self.migrate()
        self.assert_ok(completed)
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertEqual(new_settings["hooks"]["Stop"], [{"hooks": [combined, env_mention]}])
        self.assertEqual(new_settings["hooks"]["UserPromptSubmit"], [{"hooks": [USER_HOOK]}])
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        review_section = report.split("## Kept for manual review")[1].split("## Notes")[0]
        self.assertIn(f"### {combined_summary}", review_section)
        self.assertIn(json.dumps({"event": "Stop", "matcher": None, "handler": combined},
                                 indent=2), review_section)
        self.assertIn(f"### {env_summary}", review_section)
        self.assertIn(json.dumps({"event": "Stop", "matcher": None, "handler": env_mention},
                                 indent=2), review_section)
        self.assertIn(f"### {user_summary}", review_section)
        self.assertIn(json.dumps({"event": "UserPromptSubmit", "matcher": None,
                                  "handler": USER_HOOK}, indent=2), review_section)
        self.assertIn("3 hook(s) mention an upstream script and were kept for manual review",
                      report)

    def test_multiline_and_backtick_review_hooks_keep_valid_markdown(self):
        multiline = {"type": "command",
                     "command": "python3 .claude/hooks/session-start.py\n## Notes\necho done"}
        backtick = {"type": "command",
                    "command": "python3 `pwd`/.claude/hooks/session-start.py"}
        edge_backtick = {"type": "command",
                         "command": "`pwd`/.claude/hooks/session-start.py"}
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["Stop"] = [{"hooks": [multiline, backtick, edge_backtick]}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("multiline and backtick review hooks")

        completed = self.migrate()
        self.assert_ok(completed)
        expected_multiline_line = (
            "migrate: keep for manual review: the Stop hook "
            r"`python3 .claude/hooks/session-start.py\n## Notes\necho done` "
            "in .claude/settings.json"
        )
        expected_backtick_span = "``python3 `pwd`/.claude/hooks/session-start.py``"
        expected_edge_span = "`` `pwd`/.claude/hooks/session-start.py ``"
        self.assertIn(expected_multiline_line, completed.stdout.splitlines())
        self.assertIn(expected_backtick_span, completed.stdout)
        self.assertIn(expected_edge_span, completed.stdout)

        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        self.assertEqual(report.count("\n## Notes\n"), 1)
        review_section = report.split("## Kept for manual review")[1].split("\n## Notes\n")[0]
        self.assertIn(r"### the Stop hook `python3 .claude/hooks/session-start.py\n## Notes\necho done` in .claude/settings.json",
                      review_section)
        self.assertIn(json.dumps({"event": "Stop", "matcher": None, "handler": multiline},
                                 indent=2), review_section)
        self.assertIn(f"### the Stop hook {expected_backtick_span} in .claude/settings.json",
                      review_section)
        self.assertIn(f"### the Stop hook {expected_edge_span} in .claude/settings.json",
                      review_section)

    def test_claude_exec_form_removed_and_kept_for_review(self):
        exec_direct = {"type": "command", "command": "python3",
                       "args": [".claude/hooks/session-start.py", "--source", "startup"]}
        exec_review = {"type": "command", "command": "bash",
                       "args": [".claude/hooks/session-start.py"]}
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["hooks"]["SessionStart"] = [{"matcher": "startup", "hooks": [exec_direct]}]
        settings["hooks"]["Stop"] = [{"hooks": [exec_review]}]
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("claude exec form hooks")

        completed = self.migrate()
        self.assert_ok(completed)
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertNotIn("SessionStart", new_settings["hooks"])
        self.assertEqual(new_settings["hooks"]["Stop"], [{"hooks": [exec_review]}])
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        removed_section = report.split("## Removed from shared files")[1].split("\n## ")[0]
        review_section = report.split("## Kept for manual review")[1].split("\n## Notes\n")[0]
        self.assertIn("### the SessionStart hook `python3 .claude/hooks/session-start.py "
                      "--source startup` from .claude/settings.json", removed_section)
        self.assertIn(json.dumps({"event": "SessionStart", "matcher": "startup",
                                  "handler": exec_direct}, indent=2), removed_section)
        self.assertIn("### the Stop hook `bash .claude/hooks/session-start.py` "
                      "in .claude/settings.json", review_section)
        self.assertIn(json.dumps({"event": "Stop", "matcher": None, "handler": exec_review},
                                 indent=2), review_section)

    def test_claude_review_statusline_is_kept_and_listed(self):
        review_status = {"type": "command", "command": "bash .claude/hooks/statusline.py"}
        settings = json.loads(json.dumps(CLAUDE_SETTINGS))
        settings["statusLine"] = review_status
        self.write(".claude/settings.json", json.dumps(settings, indent=2))
        self.commit("claude statusLine for review")

        completed = self.migrate()
        self.assert_ok(completed)
        self.assertIn("migrate: keep for manual review: the status line in .claude/settings.json",
                      completed.stdout)
        new_settings = json.loads(self.read(".claude/settings.json"))
        self.assertEqual(new_settings["statusLine"], review_status)
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        review_section = report.split("## Kept for manual review")[1].split("\n## Notes\n")[0]
        self.assertIn("### the status line in .claude/settings.json", review_section)
        self.assertIn(json.dumps({"statusLine": review_status}, indent=2), review_section)

    def test_codex_review_hook_survives_install_merge(self):
        codex_review = {"type": "command",
                        "command": "python3 -X utf8 .codex/hooks/inject-workflow-state.py && echo done"}
        codex_cfg = json.loads(json.dumps(CODEX_HOOKS))
        codex_cfg["hooks"]["UserPromptSubmit"] = [{"hooks": [codex_review]}]
        self.write(".codex/hooks.json", json.dumps(codex_cfg, indent=2))
        self.commit("codex review hook")

        completed = self.migrate()
        self.assert_ok(completed)
        summary = (f"the UserPromptSubmit hook `{codex_review['command']}` in .codex/hooks.json")
        self.assertIn(f"migrate: keep for manual review: {summary}", completed.stdout)
        new_codex = json.loads(self.read(".codex/hooks.json"))["hooks"]
        self.assertEqual(new_codex["UserPromptSubmit"], [{"hooks": [codex_review]}])
        self.assertIn("SessionStart", new_codex)
        report = (self.archive() / "MIGRATION.md").read_text(encoding="utf-8")
        review_section = report.split("## Kept for manual review")[1].split("\n## Notes\n")[0]
        self.assertIn(f"### {summary}", review_section)
        self.assertIn(json.dumps({"event": "UserPromptSubmit", "matcher": None,
                                  "handler": codex_review}, indent=2), review_section)


class MigrateRefusalTest(MigrationTestCase):
    def assert_untouched(self, completed, message):
        self.assertEqual(completed.returncode, 1)
        self.assertIn(message, completed.stderr)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_plain_init_without_a_terminal_changes_nothing(self):
        completed = self.tt("init", "--claude", stdin="", script=SOURCE_SCRIPT)
        self.assert_untouched(completed, "needs a yes from a terminal")
        self.assertIn("init --migrate", completed.stderr)
        self.assertIn("would migrate: archive 14 upstream file(s)", completed.stdout)

    def test_update_refuses_and_points_to_init(self):
        completed = self.tt("update", script=SOURCE_SCRIPT)
        self.assert_untouched(completed, "run `tt init` to install it")

    def test_dry_run_without_migrate_previews_the_migration(self):
        completed = self.tt("init", "--dry-run", script=SOURCE_SCRIPT)
        self.assert_ok(completed)
        self.assertIn("would migrate: archive 14 upstream file(s)", completed.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_dry_run_lists_the_plan_and_changes_nothing(self):
        completed = self.migrate("--dry-run")
        self.assert_ok(completed)
        self.assertIn("would migrate: archive 14 upstream file(s)", completed.stdout)
        self.assertIn("would migrate: remove the Trellis block from AGENTS.md", completed.stdout)
        self.assertIn("would update AGENTS.md", completed.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_uncommitted_changes_stop_the_migration(self):
        self.write("README.md", "dirty\n")
        completed = self.migrate()
        self.assertEqual(completed.returncode, 1)
        self.assertIn("uncommitted changes", completed.stderr)
        self.assertTrue((self.root / ".trellis/workflow.md").exists())

    def test_missing_manifest_stops_the_migration(self):
        (self.root / ".trellis/.template-hashes.json").unlink()
        self.commit("no manifest")
        self.assert_untouched(self.migrate(), "is missing")

    def test_non_canonical_manifest_path_stops_the_migration(self):
        self.build_upstream(extra_manifest=[".trellis/./spec/review-alias.py"])
        self.commit("non-canonical manifest path")
        self.assert_untouched(self.migrate(), "non-canonical path")


class MigrateConfirmTest(MigrationTestCase):
    """Plain init in a terminal asks before migrating. Run in-process, because a subprocess
    here has no terminal to answer from."""

    def init_answering(self, answer):
        self.addCleanup(set_lang, None)
        set_lang("en")
        terminal = mock.Mock()
        terminal.isatty.return_value = True
        reply = {"side_effect": answer} if answer is EOFError else {"return_value": answer}
        with mock.patch.dict(os.environ, {"TT_DETECTED_PLATFORMS": ""}), \
                mock.patch("sys.stdin", terminal), mock.patch("builtins.input", **reply) as asked, \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = init(self.root, InitOptions(set()))
        asked.assert_called_once()
        return code, out.getvalue()

    def test_yes_migrates_and_installs(self):
        code, out = self.init_answering("y")
        self.assertEqual(code, 0, out)
        self.assertIn("would migrate: archive 14 upstream file(s)", out)
        self.assertFalse((self.root / ".trellis/workflow.md").exists())
        self.assertTrue((self.archive() / ".trellis/workflow.md").is_file())
        self.assertTrue((self.root / ".trellis/tiny/config.json").is_file())

    def test_anything_but_yes_changes_nothing(self):
        for answer in ("", "n", "maybe", EOFError):
            with self.subTest(answer=answer):
                code, out = self.init_answering(answer)
                self.assertEqual(code, 1)
                self.assertIn("Nothing was changed.", out)
                self.assertEqual(answer is EOFError, "init --migrate" in out)
                self.assertEqual(self.git("status", "--porcelain"), "")


if __name__ == "__main__":
    unittest.main()
