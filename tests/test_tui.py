"""Unit and integration tests for the zero-dependency inline checkbox TUI."""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import unittest
from unittest import mock

from support import SOURCE_SCRIPT, RepoTestCase

from ttlib.errors import TinyError
from ttlib.i18n import set_lang
from ttlib.install import InitOptions, _prompt_platforms, init
from ttlib.tui import (
    HIDE_CURSOR,
    SHOW_CURSOR,
    CheckboxOption,
    CheckboxState,
    can_use_tui,
    checkbox_select,
    decode_single_char,
    display_width,
    render_checkbox,
)

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)


class CheckboxStateTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_lang, None)
        set_lang("en")
        self.options = [
            CheckboxOption("claude", "Claude Code", checked=True),
            CheckboxOption("codex", "Codex", checked=False),
            CheckboxOption("antigravity", "Antigravity", checked=True, tag=" [detected]"),
        ]

    def test_navigation_and_toggle(self):
        state = CheckboxState(self.options)
        self.assertEqual(state.cursor, 0)
        self.assertEqual(state.selected_values(), ["claude", "antigravity"])

        # Wrap around upwards from 0 -> last item.
        self.assertIsNone(state.handle_key("up"))
        self.assertEqual(state.cursor, 2)
        # Toggle off antigravity.
        self.assertIsNone(state.handle_key("toggle"))
        self.assertEqual(state.selected_values(), ["claude"])
        # Wrap around downwards from last -> 0, then down -> 1 (codex) and toggle on.
        state.handle_key("down")
        self.assertEqual(state.cursor, 0)
        state.handle_key("down")
        self.assertEqual(state.cursor, 1)
        state.handle_key("toggle")
        self.assertEqual(state.selected_values(), ["claude", "codex"])

    def test_toggle_all_invert_and_digit_shortcuts(self):
        state = CheckboxState(self.options)
        state.handle_key("toggle_all")
        self.assertEqual(state.selected_values(), ["claude", "codex", "antigravity"])
        state.handle_key("toggle_all")
        self.assertEqual(state.selected_values(), [])
        state.handle_key("invert")
        self.assertEqual(state.selected_values(), ["claude", "codex", "antigravity"])

        # Digit 2 toggles codex and moves cursor to index 1.
        state.handle_key("2")
        self.assertEqual(state.cursor, 1)
        self.assertEqual(state.selected_values(), ["claude", "antigravity"])
        # Out-of-range digit is ignored safely.
        state.handle_key("9")
        self.assertEqual(state.cursor, 1)

    def test_empty_submit_sets_error_until_selection_made(self):
        state = CheckboxState(self.options)
        state.handle_key("toggle_all")
        state.handle_key("toggle_all")
        self.assertIsNone(state.handle_key("submit"))
        self.assertIn("Select at least one", state.error)

        state.handle_key("toggle")
        self.assertEqual(state.error, "")
        self.assertEqual(state.handle_key("submit"), "submit")

    def test_cancel_and_single_char_decoding(self):
        state = CheckboxState(self.options)
        self.assertEqual(state.handle_key("cancel"), "cancel")
        self.assertEqual(decode_single_char("\r"), "submit")
        self.assertEqual(decode_single_char("\n"), "submit")
        self.assertEqual(decode_single_char(" "), "toggle")
        self.assertEqual(decode_single_char("\x03"), "cancel")
        self.assertEqual(decode_single_char("k"), "up")
        self.assertEqual(decode_single_char("j"), "down")
        self.assertEqual(decode_single_char("a"), "toggle_all")
        self.assertEqual(decode_single_char("i"), "invert")
        self.assertEqual(decode_single_char("3"), "3")
        self.assertEqual(decode_single_char("z"), "")


class CheckboxRenderAndLoopTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_lang, None)
        set_lang("zh")

    def test_rendered_lines_never_exceed_narrow_terminal_width(self):
        options = [
            CheckboxOption(
                "claude",
                "Claude Code（原生 Hook + 独立审查 + .claude/skills）",
                checked=True,
                tag=" [本机检测到]",
            ),
            CheckboxOption(
                "dsh",
                "DeepSeek Harness（.dsh/skills + 原生 Cordis 插件包）",
                checked=False,
                tag=" [已启用]",
            ),
        ]
        state = CheckboxState(options)
        state.error = "请至少选择一项。"
        for cols in (40, 60, 100):
            lines = render_checkbox("请选择最终要启用的平台：", "  （提示文字测试）", state, cols)
            for line in lines:
                plain = strip_ansi(line)
                self.assertLessEqual(display_width(plain), cols - 1, f"cols={cols}: {plain!r}")

    def test_checkbox_select_interactive_sequence_and_cursor_restore(self):
        options = [
            CheckboxOption("claude", "Claude Code", checked=True),
            CheckboxOption("codex", "Codex", checked=False),
            CheckboxOption("antigravity", "Antigravity", checked=False),
        ]
        keys = iter(["toggle", "submit", "down", "down", "toggle", "submit"])
        buf = io.StringIO()
        picked = checkbox_select(
            title="请选择平台：",
            options=options,
            summary_label="已选择平台：",
            format_value=lambda code: code.upper(),
            read_key=lambda: next(keys),
            stream=buf,
            columns=80,
        )
        self.assertEqual(picked, {"antigravity"})
        output = buf.getvalue()
        self.assertIn(HIDE_CURSOR, output)
        self.assertIn(SHOW_CURSOR, output)
        self.assertIn("请至少选择一项", output)
        self.assertIn("ANTIGRAVITY", strip_ansi(output))

    def test_checkbox_select_cancel_restores_cursor_and_raises_tiny_error(self):
        options = [CheckboxOption("claude", "Claude Code", checked=True)]
        for trigger in (lambda: "cancel", mock.Mock(side_effect=KeyboardInterrupt)):
            buf = io.StringIO()
            with self.assertRaises(TinyError):
                checkbox_select(
                    title="Select:",
                    options=options,
                    summary_label="Selected:",
                    read_key=trigger,
                    stream=buf,
                    columns=80,
                )
            self.assertIn(SHOW_CURSOR, buf.getvalue())

    def test_can_use_tui_respects_plain_prompt_env_var(self):
        with mock.patch.dict(os.environ, {"TT_PLAIN_PROMPT": "1"}):
            self.assertFalse(can_use_tui())


class InitTuiIntegrationTest(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(set_lang, None)
        set_lang("en")

    def test_reinit_uses_checkbox_tui_when_available_to_add_and_remove_platforms(self):
        self.assert_ok(self.tt("init", "--dsh", script=SOURCE_SCRIPT))
        self.commit("initial dsh")

        # Initial pre-selection with recorded={dsh}, detected={claude, antigravity, dsh}:
        # cursor=0 (claude, checked), 1 (codex), 2 (antigravity, checked), 3 (dsh, checked), 4 (generic).
        # Press '4' (moves to dsh and unchecks it), then Enter -> {claude, antigravity}.
        keys = iter(["4", "submit"])
        buf = io.StringIO()
        real_select = checkbox_select

        def fake_select(*args, **kwargs):
            kwargs["read_key"] = lambda: next(keys)
            kwargs["stream"] = buf
            kwargs["columns"] = 90
            return real_select(*args, **kwargs)

        with mock.patch.dict(os.environ, {"TT_DETECTED_PLATFORMS": "claude,antigravity,dsh"}), \
                mock.patch("ttlib.install._is_interactive", return_value=True), \
                mock.patch("ttlib.install.can_use_tui", return_value=True), \
                mock.patch("ttlib.install.checkbox_select", side_effect=fake_select), \
                contextlib.redirect_stdout(io.StringIO()):
            code = init(self.root, InitOptions(set()))

        self.assertEqual(code, 0)
        config = json.loads(self.read(".trellis/tiny/config.json"))
        self.assertEqual(config["platforms"], ["antigravity", "claude"])
        self.assertFalse((self.root / ".dsh").exists())
        self.assertTrue((self.root / ".claude/settings.local.json").is_file())
        self.assertTrue((self.root / ".agents/hooks.json").is_file())
        plain = strip_ansi(buf.getvalue())
        self.assertIn("[enabled]", plain)
        self.assertIn("[detected]", plain)
        self.assertIn("Antigravity", plain)
        self.assertIn("Claude Code", plain)

    def test_plain_prompt_fallback_works_when_tui_disabled(self):
        with mock.patch("ttlib.install.can_use_tui", return_value=False), \
                mock.patch("builtins.input", return_value="1, 3"), \
                contextlib.redirect_stdout(io.StringIO()):
            picked = _prompt_platforms({"dsh"}, recorded={"dsh"})
        self.assertEqual(picked, {"claude", "antigravity"})


if __name__ == "__main__":
    unittest.main()
