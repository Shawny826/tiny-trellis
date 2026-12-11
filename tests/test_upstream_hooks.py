"""Pure-function tests for upstream hook command classification and ownership scope."""
import os
import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
from ttlib.hookcommand import _preprocess_command, _tokenize, command_kind
from ttlib.upstream import classify, is_archivable_path, owned_paths, scrub_hooks

OWNED = {".claude/hooks/review-old.py"}


class UpstreamHookClassifierTest(unittest.TestCase):
    def setUp(self):
        self.root = Path("D:/repo with space") if os.name == "nt" else Path("/tmp/repo with space")

    def test_quoted_root_path_with_spaces_is_upstream(self):
        cmd = f'python3 "{self.root.as_posix()}/.claude/hooks/review-old.py"'
        self.assertEqual(command_kind({"command": cmd}, OWNED, self.root),
                         ("upstream", ".claude/hooks/review-old.py"))

    def test_quoted_outside_path_with_space_before_relative_fragment_is_review(self):
        cmd = 'python3 "D:/Outside/Other .claude/hooks/review-old.py"'
        self.assertEqual(command_kind({"command": cmd}, OWNED, self.root), ("review", None))

    def test_quoted_windows_interpreter_and_backslash_script_is_upstream(self):
        cmd = r'"C:\Python39\python.exe" .claude\hooks\review-old.py'
        self.assertEqual(command_kind({"command": cmd}, OWNED, self.root),
                         ("upstream", ".claude/hooks/review-old.py"))

    def test_unbalanced_quotes_review_only_when_owned_path_mentioned(self):
        with_owned = 'python3 "unbalanced .claude/hooks/review-old.py'
        with_backslash = r'python3 "unbalanced .claude\hooks\review-old.py'
        without_owned = 'python3 "unbalanced .claude/hooks/something-else.py'
        self.assertEqual(command_kind({"command": with_owned}, OWNED, self.root),
                         ("review", None))
        self.assertEqual(command_kind({"command": with_backslash}, OWNED, self.root),
                         ("review", None))
        self.assertEqual(command_kind({"command": without_owned}, OWNED, self.root),
                         ("other", None))

    def test_hash_is_not_treated_as_a_comment(self):
        self.assertEqual(
            command_kind({"command": "python3 .claude/hooks/review-old.py#local"}, OWNED, self.root),
            ("review", None),
        )
        self.assertEqual(
            command_kind({"command": 'python3 ".claude/hooks/review-old.py#unbalanced'}, OWNED, self.root),
            ("review", None),
        )
        self.assertEqual(
            command_kind({"command": 'python3 .claude/hooks/review-old.py#unbalanced"'}, OWNED, self.root),
            ("review", None),
        )

    def test_escaped_space_matches_quoted_root_parity(self):
        root = Path("/work/My Project")
        owned = {".claude/hooks/session-start.py"}
        escaped = r"python3 /work/My\ Project/.claude/hooks/session-start.py"
        quoted = 'python3 "/work/My Project/.claude/hooks/session-start.py"'
        expected = ("upstream", ".claude/hooks/session-start.py")
        self.assertEqual(command_kind({"command": escaped}, owned, root), expected)
        self.assertEqual(command_kind({"command": quoted}, owned, root), expected)

    def test_bash_comments_and_literal_hashes(self):
        owned = {".claude/hooks/session-start.py"}
        self.assertEqual(
            command_kind(
                {"command": "python3 .claude/hooks/check-branch.py # replaces .claude/hooks/session-start.py"},
                owned,
                self.root,
            ),
            ("review", None),
        )
        self.assertEqual(
            command_kind({"command": "python3 .claude/hooks/session-start.py # note"}, owned, self.root),
            ("upstream", ".claude/hooks/session-start.py"),
        )
        self.assertEqual(
            command_kind({"command": "python3 .claude/hooks/session-start.py#local"}, owned, self.root),
            ("review", None),
        )
        self.assertEqual(
            command_kind({"command": 'python3 "a # b/.claude/hooks/session-start.py"'}, owned, self.root),
            ("review", None),
        )

    def test_windows_interpreter_and_backslash_session_start(self):
        owned = {".claude/hooks/session-start.py"}
        cmd = r'"C:\Python39\python.exe" .claude\hooks\session-start.py'
        self.assertEqual(command_kind({"command": cmd}, owned, self.root),
                         ("upstream", ".claude/hooks/session-start.py"))

    def test_bash_escaped_special_chars_and_unc_paths(self):
        owned = {".claude/hooks/session-start.py"}
        expected = ("upstream", ".claude/hooks/session-start.py")

        copy_root = Path("/work/Project (copy)")
        escaped_parens = r"python3 /work/Project\ \(copy\)/.claude/hooks/session-start.py"
        quoted_parens = 'python3 "/work/Project (copy)/.claude/hooks/session-start.py"'
        self.assertEqual(command_kind({"command": escaped_parens}, owned, copy_root), expected)
        self.assertEqual(command_kind({"command": quoted_parens}, owned, copy_root), expected)

        quote_root = Path("/work/O'Brien")
        escaped_quote = r"python3 /work/O\'Brien/.claude/hooks/session-start.py"
        comment_after_escaped_quote = (
            r"python3 /work/O\'Brien/.claude/hooks/check-branch.py "
            "# replaces .claude/hooks/session-start.py"
        )
        self.assertEqual(command_kind({"command": escaped_quote}, owned, quote_root), expected)
        self.assertEqual(command_kind({"command": comment_after_escaped_quote}, owned, quote_root),
                         ("review", None))

        escaped_hash = r"python3 \#notacomment .claude/hooks/session-start.py"
        self.assertEqual(_tokenize(_preprocess_command(escaped_hash)),
                         ["python3", "#notacomment", ".claude/hooks/session-start.py"])
        self.assertEqual(command_kind({"command": escaped_hash}, owned, self.root), ("review", None))
        escaped_hash_arg = r"python3 .claude/hooks/session-start.py \#notacomment"
        self.assertEqual(command_kind({"command": escaped_hash_arg}, owned, self.root), expected)

        unc_cmd = r"python3 \\server\share\x.py"
        self.assertEqual(_tokenize(_preprocess_command(unc_cmd)), ["python3", r"\\server\share\x.py"])
        self.assertEqual(command_kind({"command": unc_cmd}, owned, self.root), ("other", None))

    def test_native_windows_paths_keep_backslashes_and_special_chars_literal(self):
        owned = {".claude/hooks/session-start.py"}
        expected = ("upstream", ".claude/hooks/session-start.py")

        bracket_cmd = r"python C:\Work\[Archive]\repo\.claude\hooks\session-start.py"
        self.assertEqual(command_kind({"command": bracket_cmd}, owned, Path("C:/Work/[Archive]/repo")),
                         expected)

        paren_cmd = r"python C:\Work\(old)\repo\.claude\hooks\session-start.py"
        self.assertEqual(command_kind({"command": paren_cmd}, owned, Path("C:/Work/(old)/repo")),
                         expected)

        unc_bracket_cmd = r"python \\server\share\[Archive]\repo\.claude\hooks\session-start.py"
        self.assertEqual(
            command_kind({"command": unc_bracket_cmd}, owned, Path("//server/share/[Archive]/repo")),
            expected,
        )

        chained_cmd = r"python C:\Work\repo\.claude\hooks\session-start.py;echo"
        self.assertEqual(
            _tokenize(_preprocess_command(chained_cmd)),
            ["python", r"C:\Work\repo\.claude\hooks\session-start.py", ";", "echo"],
        )
        self.assertEqual(command_kind({"command": chained_cmd}, owned, Path("C:/Work/repo")),
                         ("review", None))

    def test_direct_calls_with_options_arguments_and_exec_form(self):
        owned = {".claude/hooks/session-start.py", ".codex/hooks/x.py"}
        cases = [
            ({"command": "python3 .claude/hooks/session-start.py --source startup"},
             ".claude/hooks/session-start.py"),
            ({"command": 'python3 -X utf8 .codex/hooks/x.py arg1 "arg two"'},
             ".codex/hooks/x.py"),
            ({"command": "py -3 .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "py -V:PythonCore/3.15 .claude/hooks/session-start.py --source startup"},
             ".claude/hooks/session-start.py"),
            ({"command": "py -V:pythoncore/3.15 .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "py -V:3.12 .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "py", "args": ["-V:pythoncore/3.15", ".claude/hooks/session-start.py"]},
             ".claude/hooks/session-start.py"),
            ({"command": "python3 -Xutf8 -u .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "python3 -uB .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "python3 -IXutf8 .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "python3 -uX utf8 .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "python3 -W ignore --check-hash-based-pycs always .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": "python3 -- .claude/hooks/session-start.py"},
             ".claude/hooks/session-start.py"),
            ({"command": r'"C:\Python39\python.exe" .claude\hooks\session-start.py --x'},
             ".claude/hooks/session-start.py"),
            ({"command": "python3", "args": [".claude/hooks/session-start.py", "--source", "startup"]},
             ".claude/hooks/session-start.py"),
            ({"command": "py", "args": ["-3", "${CLAUDE_PROJECT_DIR}/.claude/hooks/session-start.py"]},
             ".claude/hooks/session-start.py"),
        ]
        for entry, expected_script in cases:
            with self.subTest(entry=entry):
                self.assertEqual(command_kind(entry, owned, self.root), ("upstream", expected_script))

    def test_ambiguous_combined_and_mentioning_entries_are_review(self):
        owned = {".claude/hooks/session-start.py"}
        cases = [
            {"command": "python3 .claude/hooks/session-start.py && echo hi"},
            {"command": "python3 .claude/hooks/session-start.py; echo"},
            {"command": "python3 .claude/hooks/session-start.py | tee log"},
            {"command": "python3 .claude/hooks/session-start.py > out.log"},
            {"command": "python3 .claude/hooks/session-start.py 2>/dev/null"},
            {"command": "python3 $(pwd)/.claude/hooks/session-start.py"},
            {"command": "python3 `pwd`/.claude/hooks/session-start.py"},
            {"command": "bash .claude/hooks/session-start.py"},
            {"command": 'bash -c "python3 .claude/hooks/session-start.py"'},
            {"command": "python3 -c \"import runpy; runpy.run_path('.claude/hooks/session-start.py')\""},
            {"command": "python3 -m pkg .claude/hooks/session-start.py"},
            {"command": "python3 -cprint() .claude/hooks/session-start.py"},
            {"command": "python3 -mpkg .claude/hooks/session-start.py"},
            {"command": "python3 -Icpass .claude/hooks/session-start.py"},
            {"command": "python3 -Impy_compile .claude/hooks/session-start.py"},
            {"command": 'python3 -uc "print(\'.claude/hooks/session-start.py\')"'},
            {"command": "python3 - .claude/hooks/session-start.py"},
            {"command": "TRELLIS_HOOK=.claude/hooks/session-start.py my-runner"},
            {"command": "X=1 python3 .claude/hooks/session-start.py"},
            {"command": "echo see .claude/hooks/session-start.py for details"},
            {"command": "python3 .claude/hooks/check-branch.py # replaces .claude/hooks/session-start.py"},
            {"command": 'python3 "unbalanced .claude/hooks/session-start.py'},
            {"command": "python3 .claude/hooks/session-start.py\necho"},
            {"command": "bash", "args": [".claude/hooks/session-start.py"]},
        ]
        for entry in cases:
            with self.subTest(entry=entry):
                self.assertEqual(command_kind(entry, owned, self.root), ("review", None))

    def test_unrelated_and_tt_own_hooks_are_other(self):
        owned = {".claude/hooks/session-start.py"}
        cases = [
            {"command": "my-own-hook"},
            {"command": "python3 .claude/hooks/my-own.py --flag"},
            {"command": f'python3 "{self.root.as_posix()}/.trellis/tiny/tt.py" status --hook'},
        ]
        for entry in cases:
            with self.subTest(entry=entry):
                self.assertEqual(command_kind(entry, owned, self.root), ("other", None))

    def test_unparseable_command_is_kept_for_review(self):
        handler = {"type": "command", "command": 'python3 "bad .claude/hooks/review-old.py'}
        raw = '{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 \\"bad .claude/hooks/review-old.py"}]}]}}'
        new_text, removed, review = scrub_hooks(raw, OWNED, ".claude/settings.json", self.root)
        self.assertEqual(new_text, raw)
        self.assertEqual(removed, [])
        self.assertEqual(review, [{"event": "Stop", "matcher": None, "handler": handler}])

    @unittest.skipUnless(os.name == "nt", "Windows case-insensitive path scope")
    def test_windows_kept_prefix_is_case_insensitive(self):
        path = ".trellis/Spec/review-old.py"
        self.assertFalse(is_archivable_path(path))
        self.assertEqual(owned_paths([path]), set())

    @unittest.skipUnless(os.name == "nt", "Windows case-insensitive shared-file dispatch")
    def test_windows_classify_puts_mixed_case_settings_into_scrubbed(self):
        with tempfile.TemporaryDirectory(prefix="tt-test-") as tmp:
            root = Path(tmp)
            settings = root / ".claude" / "Settings.json"
            settings.parent.mkdir(parents=True, exist_ok=True)
            settings.write_text("{}", encoding="utf-8")
            inventory = classify(root, [".claude/Settings.json"])
            self.assertEqual(inventory.scrubbed, [".claude/Settings.json"])
            self.assertEqual(inventory.foreign, [])

    @unittest.skipIf(os.name == "nt", "POSIX case-sensitive path scope")
    def test_posix_kept_prefix_is_case_sensitive(self):
        path = ".trellis/Spec/review-old.py"
        self.assertTrue(is_archivable_path(path))
        self.assertEqual(owned_paths([path]), {path})


if __name__ == "__main__":
    unittest.main()
