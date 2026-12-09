"""`tt install` / `tt uninstall`, and the checkout launchers in `bin/`."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from support import SOURCE_PACKAGE, SOURCE_ROOT, SOURCE_SCRIPT, make_temp_dir, remove_temp_tree

from ttlib import __version__
from ttlib.launcher import MARKER, _add_posix_user_path

WINDOWS = sys.platform == "win32"
BASH = shutil.which("bash")


def run(*args, cwd=None, env=None):
    merged_env = {**os.environ, "TT_LANG": "en", **(env or {})}
    return subprocess.run(
        list(args),
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=merged_env,
    )


class LauncherTest(unittest.TestCase):
    def setUp(self):
        self.bin = make_temp_dir()
        self.home = make_temp_dir()
        self.addCleanup(remove_temp_tree, self.bin)
        self.addCleanup(remove_temp_tree, self.home)
        # Start with a non-existent home path inside self.home so install creates it cleanly.
        self.runtime_home = self.home / "runtime"

    def tt(self, *args, script=SOURCE_SCRIPT):
        return run(
            sys.executable,
            str(script),
            *args,
            "--bin-dir",
            str(self.bin),
            "--home-dir",
            str(self.runtime_home),
        )

    def assert_ok(self, completed):
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)

    def test_install_copies_runtime_into_home_and_survives_deleted_checkout(self):
        checkout = make_temp_dir()
        (checkout / "src").mkdir()
        shutil.copy2(SOURCE_SCRIPT, checkout / "src" / "tt.py")
        shutil.copytree(SOURCE_PACKAGE, checkout / "src" / "ttlib")
        self.assert_ok(self.tt("install", script=checkout / "src" / "tt.py"))
        remove_temp_tree(checkout)
        self.assertFalse(checkout.exists())

        names = {"tt", "tt.cmd"} if WINDOWS else {"tt"}
        self.assertEqual({path.name for path in self.bin.iterdir()}, names)
        installed_script = self.runtime_home / "tt.py"
        self.assertTrue(installed_script.is_file())
        for name in names:
            text = (self.bin / name).read_text(encoding="utf-8")
            self.assertIn(MARKER, text)
            expected = installed_script.as_posix() if name == "tt" else str(installed_script)
            self.assertIn(expected, text)

        probe = run(sys.executable, str(installed_script), "--version")
        self.assert_ok(probe)
        self.assertEqual(probe.stdout.strip(), f"tiny-trellis {__version__}")

    def test_install_dev_links_directly_to_this_checkout(self):
        completed = run(
            sys.executable,
            str(SOURCE_SCRIPT),
            "install",
            "--dev",
            "--bin-dir",
            str(self.bin),
            "--home-dir",
            str(self.runtime_home),
        )
        self.assert_ok(completed)
        self.assertFalse(self.runtime_home.exists())
        names = {"tt", "tt.cmd"} if WINDOWS else {"tt"}
        for name in names:
            text = (self.bin / name).read_text(encoding="utf-8")
            self.assertIn(MARKER, text)
            self.assertIn(SOURCE_SCRIPT.as_posix() if name == "tt" else str(SOURCE_SCRIPT), text)

    @unittest.skipUnless(WINDOWS, "tt.cmd is written on Windows only")
    def test_installed_cmd_launcher_runs(self):
        self.assert_ok(self.tt("install"))
        completed = run("cmd", "/c", str(self.bin / "tt.cmd"), "--version")
        self.assert_ok(completed)
        self.assertEqual(completed.stdout.strip(), f"tiny-trellis {__version__}")

    @unittest.skipUnless(BASH, "bash is not installed")
    def test_installed_shell_launcher_runs(self):
        self.assert_ok(self.tt("install"))
        completed = run(BASH, (self.bin / "tt").as_posix(), "--version")
        self.assert_ok(completed)
        self.assertEqual(completed.stdout.strip(), f"tiny-trellis {__version__}")

    def test_reinstall_replaces_its_own_launchers_and_home(self):
        self.assert_ok(self.tt("install"))
        stale = self.runtime_home / "ttlib" / "obsolete_mod.py"
        stale.write_text("# stale\n", encoding="utf-8")
        self.assert_ok(self.tt("install"))
        self.assertFalse(stale.exists())

    def test_someone_elses_tt_or_home_is_left_alone(self):
        (self.bin / "tt").write_text("#!/bin/sh\necho another tool\n", encoding="utf-8")
        completed = self.tt("install", "--dev")
        self.assertEqual(completed.returncode, 1)
        self.assertIn("was not written by `tt install`", completed.stderr)
        self.assertEqual(
            (self.bin / "tt").read_text(encoding="utf-8"),
            "#!/bin/sh\necho another tool\n",
        )
        self.assert_ok(self.tt("uninstall"))
        self.assertTrue((self.bin / "tt").exists())

        foreign_home = self.home / "foreign"
        foreign_home.mkdir()
        (foreign_home / "important.txt").write_text("keep\n", encoding="utf-8")
        bad_home = run(
            sys.executable,
            str(SOURCE_SCRIPT),
            "install",
            "--bin-dir",
            str(self.home / "bin2"),
            "--home-dir",
            str(foreign_home),
        )
        self.assertEqual(bad_home.returncode, 1)
        self.assertTrue((foreign_home / "important.txt").is_file())

    def test_uninstall_removes_only_its_launchers_and_marked_home(self):
        self.assert_ok(self.tt("install"))
        (self.bin / "other.txt").write_text("keep\n", encoding="utf-8")
        self.assertTrue(self.runtime_home.is_dir())
        installed_script = self.runtime_home / "tt.py"
        # Invoke uninstall through the installed copy itself, matching how `tt uninstall` runs.
        self.assert_ok(self.tt("uninstall", script=installed_script))
        self.assertEqual([path.name for path in self.bin.iterdir()], ["other.txt"])
        self.assertFalse(self.runtime_home.exists())

    def test_install_invoked_via_installed_copy_uses_cwd_checkout(self):
        self.assert_ok(self.tt("install"))
        installed_script = self.runtime_home / "tt.py"
        completed = run(
            sys.executable,
            str(installed_script),
            "install",
            "--dev",
            "--bin-dir",
            str(self.bin),
            "--home-dir",
            str(self.runtime_home),
            cwd=SOURCE_ROOT,
        )
        self.assert_ok(completed)
        text = (self.bin / "tt").read_text(encoding="utf-8")
        self.assertIn(SOURCE_SCRIPT.as_posix(), text)

    def test_python_option_rejects_a_non_interpreter(self):
        completed = self.tt("install", "--python", sys.executable + "-missing")
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(list(self.bin.iterdir()), [])

    def test_posix_user_path_helper_is_idempotent(self):
        profile = self.home / ".zshrc"
        profile.write_text("# existing\n", encoding="utf-8")
        _add_posix_user_path("/tmp/tt-bin", profile)
        _add_posix_user_path("/tmp/tt-bin", profile)
        text = profile.read_text(encoding="utf-8")
        self.assertEqual(text.count('export PATH="$PATH:/tmp/tt-bin"'), 1)

    def test_add_path_flag_invokes_user_path_updater(self):
        from ttlib.cli import main
        from ttlib.i18n import set_lang

        self.addCleanup(set_lang, None)
        buf = io.StringIO()
        with mock.patch("ttlib.launcher.add_to_user_path", return_value="test-profile") as patched:
            with contextlib.redirect_stdout(buf):
                code = main(
                    [
                        "--lang",
                        "en",
                        "install",
                        "--dev",
                        "--bin-dir",
                        str(self.bin),
                        "--add-path",
                    ]
                )
        self.assertEqual(code, 0)
        patched.assert_called_once_with(Path(self.bin))
        self.assertIn("Added", buf.getvalue())


class CheckoutLauncherTest(unittest.TestCase):
    """The checkout launchers under `bin/`, used before `tt install`."""

    @unittest.skipUnless(WINDOWS, "tt.cmd is for Windows")
    def test_cmd_launcher_finds_python(self):
        completed = run("cmd", "/c", ".\\bin\\tt.cmd", "--version", cwd=SOURCE_ROOT)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stdout.strip(), f"tiny-trellis {__version__}")

    @unittest.skipUnless(BASH, "bash is not installed")
    def test_shell_launcher_finds_python(self):
        completed = run(BASH, "./bin/tt", "--version", cwd=SOURCE_ROOT)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stdout.strip(), f"tiny-trellis {__version__}")

    def test_cmd_launcher_uses_crlf(self):
        raw = (SOURCE_ROOT / "bin" / "tt.cmd").read_bytes()
        self.assertIn(b"\r\n", raw)
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))

    def test_shell_launcher_uses_lf(self):
        raw = (SOURCE_ROOT / "bin" / "tt").read_bytes()
        self.assertNotIn(b"\r", raw)

    @unittest.skipIf(WINDOWS, "POSIX executable bit is checked on POSIX hosts")
    def test_shell_launcher_is_executable(self):
        self.assertTrue(os.access(SOURCE_ROOT / "bin" / "tt", os.X_OK))

    def test_root_has_no_cli_scripts(self):
        for name in ("tt", "tt.cmd", "tt.py", "ttlib"):
            self.assertFalse((SOURCE_ROOT / name).exists(), f"{name} should not exist at repo root")


if __name__ == "__main__":
    unittest.main()
