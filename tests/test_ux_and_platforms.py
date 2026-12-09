"""End-to-end tests for new platforms, .runtime self-healing, Git onboarding, CLI views, and i18n."""
from __future__ import annotations

import ast
import contextlib
import io
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from support import SOURCE_PACKAGE, SOURCE_ROOT, SOURCE_SCRIPT, RepoTestCase, make_temp_dir, remove_temp_tree

from ttlib.i18n import resolve_lang, set_lang
from ttlib.install import InitOptions, _prompt_platforms, init


class Python39SyntaxTest(unittest.TestCase):
    def test_all_python_sources_parse_as_python_3_9(self):
        files = [SOURCE_SCRIPT, *sorted(SOURCE_PACKAGE.rglob("*.py")),
                 *sorted((SOURCE_ROOT / "tests").rglob("*.py"))]
        for path in files:
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=str(path), feature_version=(3, 9))


class PlatformArchitectureTest(RepoTestCase):
    def test_generic_platform_installs_only_shared_base(self):
        self.assert_ok(self.tt("init", "--generic", script=SOURCE_SCRIPT))
        config = json.loads(self.read(".trellis/tiny/config.json"))
        self.assertEqual(config["platforms"], ["generic"])
        self.assertTrue((self.root / "AGENTS.md").is_file())
        self.assertTrue((self.root / ".agents/skills/tt-task/SKILL.md").is_file())
        self.assertFalse((self.root / ".agents/skills/tt-digest/agents/openai.yaml").exists())
        self.assertFalse((self.root / ".agents/hooks.json").exists())
        self.assertFalse((self.root / ".claude").exists())
        self.assertFalse((self.root / ".codex").exists())

    def test_antigravity_platform_hooks_and_exclude(self):
        self.write(".agents/hooks.json", json.dumps({"my-linter": {"Stop": []}}))
        self.write(".trellis/tiny/checks/pass_check.py", "")
        self.assert_ok(self.tt("init", "--antigravity", script=SOURCE_SCRIPT))
        hooks = json.loads(self.read(".agents/hooks.json"))
        self.assertIn("my-linter", hooks)
        self.assertIn("tiny-trellis", hooks)
        self.assertIn("SessionStart", hooks["tiny-trellis"])
        self.assertIn("Stop", hooks["tiny-trellis"])
        self.assertEqual(hooks["tiny-trellis"]["Stop"][0]["timeout"], 300)
        self.assertIn("/.agents/hooks.json", self.read(".git/info/exclude"))
        self.assertNotIn(".agents/hooks.json", self.git("status", "--porcelain"))

    def test_claude_platform_does_not_inject_statusline_by_default(self):
        self.assert_ok(self.tt("init", "--claude", script=SOURCE_SCRIPT))
        settings = json.loads(self.read(".claude/settings.local.json"))
        self.assertNotIn("statusLine", settings)

        custom = {"type": "command", "command": "my-custom-status"}
        self.write(".claude/settings.local.json", json.dumps({**settings, "statusLine": custom}))
        self.assert_ok(self.tt("init", "--claude", script=SOURCE_SCRIPT))
        reloaded = json.loads(self.read(".claude/settings.local.json"))
        self.assertEqual(reloaded["statusLine"], custom)

    def test_all_flag_installs_all_native_platforms_without_duplicate_manifest_entries(self):
        self.assert_ok(self.tt("init", "--all", script=SOURCE_SCRIPT))
        config = json.loads(self.read(".trellis/tiny/config.json"))
        self.assertEqual(config["platforms"], ["antigravity", "claude", "codex", "dsh"])
        self.assertTrue((self.root / ".agents/skills/tt-digest/agents/openai.yaml").is_file())
        self.assertTrue((self.root / ".agents/hooks.json").is_file())
        self.assertTrue((self.root / ".claude/settings.local.json").is_file())
        self.assertTrue((self.root / ".codex/hooks.json").is_file())
        self.assertTrue((self.root / ".dsh/skills/tt-status/SKILL.md").is_file())


class AntigravityHookProtocolTest(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.install("--antigravity")
        self.commit("install antigravity")

    def agy_hook(self, command: str, payload: dict | None = None, env: dict | None = None):
        body = json.dumps(payload if payload is not None else {"workspacePaths": [str(self.root)]})
        return self.tt(command, "--hook", "--format", "antigravity", stdin=body, env=env)

    def test_session_start_returns_english_system_message_without_metadata(self):
        for lang in ("en", "zh"):
            res = self.agy_hook("status", env={"TT_LANG": lang})
            self.assert_ok(res)
            step = json.loads(res.stdout)["injectSteps"][0]["systemMessage"]
            self.assertIn("run commands as `", step["systemMessage"])
            self.assertNotIn("metadata", step)

    def test_empty_cwd_falls_back_to_workspace_paths(self):
        with_empty_cwd = self.agy_hook(
            "status",
            payload={"cwd": "", "workspacePaths": [str(self.root)]},
        )
        self.assert_ok(with_empty_cwd)
        step = json.loads(with_empty_cwd.stdout)["injectSteps"][0]["systemMessage"]
        self.assertIn("run commands as `", step["systemMessage"])

        with_blank_entries = self.agy_hook(
            "status",
            payload={"cwd": "   ", "workspacePaths": ["", str(self.root)]},
        )
        self.assert_ok(with_blank_entries)

        no_valid_path = self.agy_hook("status", payload={"cwd": "", "workspacePaths": []})
        self.assertEqual(no_valid_path.returncode, 1)
        self.assertIn("cwd", no_valid_path.stderr)

    def test_stop_hook_blocks_once_and_allows_on_repeat_or_pass(self):
        check_src = (
            "import json, sys\n"
            "from pathlib import Path\n"
            "needle = 'BA' + 'D'\n"
            "data = json.load(sys.stdin)\n"
            "for f in data['changed_files']:\n"
            "    p = Path(data['root']) / f\n"
            "    if p.is_file() and needle in p.read_text(encoding='utf-8'):\n"
            "        print('found forbidden marker')\n"
            "        sys.exit(1)\n"
        )
        self.write(".trellis/tiny/checks/no_bad.py", check_src)
        self.commit("add check")

        self.write("app.py", "BAD = 1\n")
        first = self.agy_hook("check")
        self.assert_ok(first)
        first_json = json.loads(first.stdout)
        self.assertEqual(first_json["decision"], "continue")
        self.assertIn("found forbidden marker", first_json["reason"])

        second = self.agy_hook("check")
        self.assert_ok(second)
        self.assertEqual(json.loads(second.stdout)["decision"], "allow")

        self.write("app.py", "GOOD = 1\n")
        fixed = self.agy_hook("check")
        self.assert_ok(fixed)
        self.assertEqual(json.loads(fixed.stdout)["decision"], "allow")

    def test_broken_stop_hook_respects_continuation_active(self):
        self.write(".trellis/tiny/.runtime/state.json", "{corrupt")
        first = self.agy_hook("check")
        self.assert_ok(first)
        self.assertEqual(json.loads(first.stdout)["decision"], "continue")

        second = self.agy_hook(
            "check",
            payload={"cwd": str(self.root), "continuationActive": True},
        )
        self.assert_ok(second)
        self.assertEqual(json.loads(second.stdout)["decision"], "allow")

        missing_cwd_retry = self.agy_hook(
            "check",
            payload={"workspacePaths": [], "continuationActive": True},
        )
        self.assert_ok(missing_cwd_retry)
        self.assertEqual(json.loads(missing_cwd_retry.stdout)["decision"], "allow")


class SelfHealingAndOnboardingTest(RepoTestCase):
    def test_cloned_repo_without_runtime_heals_from_head_and_hints_missing_hooks(self):
        self.install("--claude")
        self.commit("install tiny-trellis")

        shutil.rmtree(self.root / ".trellis/tiny/.runtime")
        (self.root / ".claude/settings.local.json").unlink()
        self.write("README.md", "edited on new laptop\n")

        status = self.tt("status")
        self.assert_ok(status)
        self.assertTrue((self.root / ".trellis/tiny/.runtime/local.json").is_file())
        self.assertTrue((self.root / ".trellis/tiny/.runtime/state.json").is_file())
        self.assertIn("1 changed file(s) since the last finish", status.stdout)
        self.assertIn("Local hooks missing for Claude Code", status.stdout)

        finished = self.tt(
            "finish",
            "--reason",
            "Edit on new laptop",
            "--no-verify",
            "docs",
            "--review",
            "self",
        )
        self.assert_ok(finished)

    def test_task_command_heals_both_runtime_files_before_new_commits(self):
        self.install("--generic")
        self.commit("install generic")
        shutil.rmtree(self.root / ".trellis/tiny/.runtime")

        # First command on the cloned machine is `task new`, followed by a commit.
        self.assert_ok(self.tt("task", "new", "Cloned work"))
        self.assertTrue((self.root / ".trellis/tiny/.runtime/local.json").is_file())
        self.assertTrue((self.root / ".trellis/tiny/.runtime/state.json").is_file())
        self.write("feature.py", "x = 1\n")
        self.commit("feature commit before status")

        # Baseline was anchored before the commit, so the committed work is still reported.
        status = self.tt("status")
        self.assert_ok(status)
        self.assertIn("changed file(s) since the last finish", status.stdout)

    def test_empty_directory_git_bootstrap_with_yes(self):
        empty = make_temp_dir()
        self.addCleanup(remove_temp_tree, empty)
        isolated_env = {
            **{k: v for k, v in subprocess.os.environ.items() if not k.startswith("GIT_")},
            "HOME": str(empty),
            "USERPROFILE": str(empty),
            "GIT_CONFIG_NOSYSTEM": "1",
            "TT_LANG": "en",
            "TT_DETECTED_PLATFORMS": "generic",
        }
        without_yes = subprocess.run(
            [sys.executable, str(SOURCE_SCRIPT), "init"],
            cwd=empty,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=isolated_env,
        )
        self.assertEqual(without_yes.returncode, 1)
        self.assertIn("not a Git repository", without_yes.stderr)

        with_yes = subprocess.run(
            [sys.executable, str(SOURCE_SCRIPT), "init", "--yes"],
            cwd=empty,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=isolated_env,
        )
        self.assertEqual(with_yes.returncode, 0, with_yes.stdout + with_yes.stderr)
        self.assertTrue((empty / ".git").is_dir())
        self.assertTrue((empty / ".trellis/tiny/config.json").is_file())

    def test_interactive_platform_selector_parsing(self):
        self.addCleanup(set_lang, None)
        set_lang("en")
        with contextlib.redirect_stdout(io.StringIO()):
            with mock.patch("builtins.input", return_value=""):
                self.assertEqual(_prompt_platforms({"antigravity"}), {"antigravity"})
            with mock.patch("builtins.input", return_value="1, 3"):
                self.assertEqual(_prompt_platforms(set()), {"claude", "antigravity"})
            with mock.patch("builtins.input", return_value="all"):
                self.assertEqual(_prompt_platforms(set()), {"claude", "codex", "antigravity", "dsh"})


class DashboardAndLanguageTest(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.install("--claude")
        self.commit("install")

    def test_task_list_and_log_in_english_and_chinese(self):
        empty_tasks = self.tt("task", "list")
        self.assert_ok(empty_tasks)
        self.assertIn("No cross-session tasks", empty_tasks.stdout)

        empty_log_zh = self.tt("--lang", "zh", "log")
        self.assert_ok(empty_log_zh)
        self.assertIn("尚无变更收尾记录", empty_log_zh.stdout)

        self.assert_ok(self.tt("task", "new", "Auth flow"))
        task_file = next((self.root / ".trellis/tasks").glob("*-auth-flow.md"))
        task_file.write_text(
            "# Auth flow\n- Status: active\n- Goal: Ship login\n- Acceptance criteria: tests pass\n\n"
            "## Done\n\n## Next\n- Add token check\n\n## Decisions\n",
            encoding="utf-8",
        )
        listed_zh = self.tt("task", "list", "--lang", "zh")
        self.assert_ok(listed_zh)
        self.assertIn("[进行中]", listed_zh.stdout)
        self.assertIn("目标：Ship login", listed_zh.stdout)
        self.assertIn("下一步：Add token check", listed_zh.stdout)

        bar_zh = self.tt("status", "--bar", "--lang", "zh")
        self.assert_ok(bar_zh)
        self.assertIn("tt | 任务:", bar_zh.stdout)
        self.assertIn("未归档改动:", bar_zh.stdout)

        self.assert_ok(self.tt("task", "close", task_file.stem))
        folded = self.tt("task", "list")
        self.assertIn("No active tasks.", folded.stdout)
        self.assertIn("1 closed task(s) hidden", folded.stdout)
        all_listed = self.tt("task", "list", "--all")
        self.assertIn("[closed]", all_listed.stdout)

        self.assert_ok(
            self.tt(
                "finish",
                "--reason",
                "Close auth task",
                "--no-verify",
                "task only",
                "--review",
                "self",
            )
        )
        self.write("README.md", "v2\n")
        self.assert_ok(
            self.tt(
                "finish",
                "--reason",
                "Second change",
                "--no-verify",
                "docs",
                "--review",
                "self",
            )
        )
        log_one = self.tt("log", "-n", "1")
        self.assert_ok(log_one)
        self.assertIn("Recent changes (1/2)", log_one.stdout)
        self.assertIn("Second change", log_one.stdout)
        self.assertNotIn("Close auth task", log_one.stdout)

    def test_locale_resolution_order(self):
        self.assertEqual(resolve_lang("zh", env={"TT_LANG": "en"}), "zh")
        self.assertEqual(resolve_lang(None, env={"TT_LANG": "zh-CN"}), "zh")
        self.assertEqual(resolve_lang(None, env={"LC_ALL": "zh_CN.UTF-8"}), "zh")
        self.assertEqual(resolve_lang(None, env={"LANG": "en_US.UTF-8"}), "en")


if __name__ == "__main__":
    unittest.main()
