"""Offline main-flow, redirect-rejection, env-hygiene, and CLI --dry-run tests."""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import unittest
import urllib.error
import urllib.request
import urllib.response
from email.message import Message
from pathlib import Path
from typing import Any, Dict, List, Optional
from unittest import mock

import support

SCRIPT_PATH = support.SOURCE_ROOT / ".github" / "scripts" / "upstream_watch.py"
TRELLIS_NOTES = "https://docs.trytrellis.app/changelog/{tag}"
MINI_NOTES = "https://github.com/Tiger-zzZ/mini-trellis/blob/main/docs/releases/{tag}.md"
MINI_CHANGELOG = "https://github.com/Tiger-zzZ/mini-trellis/blob/main/CHANGELOG.md"


def _load_module():
    spec = importlib.util.spec_from_file_location("upstream_watch", SCRIPT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load spec for {}".format(SCRIPT_PATH))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


uw = _load_module()
import upstream_watch_io as uw_io  # noqa: E402


class _FakeHttpResponse:
    def __init__(self, payload: Any = None, status: int = 200, headers: Optional[Dict[str, str]] = None) -> None:
        self._body = b"" if payload is None else json.dumps(payload).encode("utf-8")
        self._status = status
        self.headers = headers or {}

    def read(self) -> bytes:
        return self._body

    def getcode(self) -> int:
        return self._status

    def __enter__(self) -> "_FakeHttpResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


def _entry(repo: str, remote: str, notes_url: str, seen_tags: List[str], changelog_url: Optional[str] = None) -> Dict[str, Any]:
    item: Dict[str, Any] = {"repo": repo, "remote": remote, "notes_url": notes_url, "seen_tags": seen_tags}
    if changelog_url is not None:
        item["changelog_url"] = changelog_url
    return item


class TransportSecurityTest(unittest.TestCase):
    def test_authenticated_transport_rejects_redirects_without_following(self) -> None:
        self.assertTrue(any(isinstance(h, uw._NoRedirectHandler) for h in uw._API_OPENER.handlers))
        self.assertFalse(any(type(h) is urllib.request.HTTPRedirectHandler for h in uw._API_OPENER.handlers))

        class _FakeRedirectTransport(urllib.request.BaseHandler):
            def __init__(self, status: int) -> None:
                self.status = status
                self.calls: List[Any] = []

            def https_open(self, req):
                self.calls.append((req.get_method(), req.full_url, req.get_header("Authorization")))
                hdrs = Message()
                hdrs["Location"] = "https://evil.invalid/steal"
                resp = urllib.response.addinfourl(io.BytesIO(b"moved"), hdrs, req.full_url, code=self.status)
                resp.msg = "Redirect"
                return resp

        cases = (
            ("POST", 301, lambda: uw.create_issue("https://api.example.invalid", "o/r", "dummy-tok", "T", "B")),
            ("POST", 302, lambda: uw.create_issue("https://api.example.invalid", "o/r", "dummy-tok", "T", "B")),
            ("POST", 303, lambda: uw.create_issue("https://api.example.invalid", "o/r", "dummy-tok", "T", "B")),
            ("GET", 302, lambda: uw.list_open_issues("https://api.example.invalid", "o/r", "dummy-tok")),
            ("GET", 307, lambda: uw.list_open_issues("https://api.example.invalid", "o/r", "dummy-tok")),
        )
        for method, status, invoke in cases:
            transport = _FakeRedirectTransport(status)
            opener = urllib.request.OpenerDirector()
            for handler in (transport, uw._NoRedirectHandler(), urllib.request.HTTPErrorProcessor(), urllib.request.HTTPDefaultErrorHandler()):
                opener.add_handler(handler)
            with mock.patch.object(uw_io, "_API_OPENER", opener):
                with self.assertRaises(uw.WatchError) as ctx:
                    invoke()
            self.assertEqual(len(transport.calls), 1)
            self.assertEqual(transport.calls[0][0], method)
            self.assertIn(str(status), str(ctx.exception))
            self.assertIn("https://evil.invalid/steal", str(ctx.exception))


class MainFlowMockTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = support.make_temp_dir()
        self.addCleanup(support.remove_temp_tree, self.temp_dir)
        self.env = {"GITHUB_TOKEN": "dummy-tok", "GITHUB_REPOSITORY": "o/r"}

    def _write_baseline(self, repos: List[Dict[str, Any]]) -> Path:
        path = self.temp_dir / "baseline.json"
        path.write_text(json.dumps({"repositories": repos}) + "\n", encoding="utf-8")
        return path

    def _run_main(self, argv: List[str], env: Optional[Dict[str, str]] = None):
        buf = io.StringIO()
        with mock.patch.dict(os.environ, self.env if env is None else env, clear=True):
            with contextlib.redirect_stdout(buf):
                code = uw.main(argv)
        return code, buf.getvalue()

    def test_missing_env_fails_before_git_and_http(self) -> None:
        baseline = self._write_baseline([_entry("mindfold-ai/Trellis", "fake://t", TRELLIS_NOTES, ["v0.6.17"])])
        for bad_env, expected in (
            ({"GITHUB_REPOSITORY": "o/r"}, "GITHUB_TOKEN"),
            ({"GITHUB_TOKEN": "dummy-tok"}, "GITHUB_REPOSITORY"),
            ({"GITHUB_TOKEN": "dummy-tok", "GITHUB_REPOSITORY": "bad"}, "GITHUB_REPOSITORY"),
        ):
            with mock.patch.object(uw, "fetch_remote_tags") as m_git, mock.patch.object(uw_io._API_OPENER, "open") as m_api, mock.patch("urllib.request.urlopen") as m_pub:
                with self.assertRaises(uw.WatchError) as ctx:
                    self._run_main(["--baseline", str(baseline)], env=bad_env)
            self.assertIn(expected, str(ctx.exception))
            m_git.assert_not_called()
            m_api.assert_not_called()
            m_pub.assert_not_called()

    def test_no_new_tags_and_second_page_dedupe_skip_post(self) -> None:
        baseline = self._write_baseline([_entry("mindfold-ai/Trellis", "fake://t", TRELLIS_NOTES, ["v0.6.17"])])
        with mock.patch.object(uw, "fetch_remote_tags", return_value={"v0.6.17"}):
            with mock.patch.object(uw_io._API_OPENER, "open") as m_api:
                code, out = self._run_main(["--baseline", str(baseline)])
        self.assertEqual(code, 0)
        self.assertIn("no new tags", out)
        m_api.assert_not_called()

        marker = uw.format_dedupe_marker("mindfold-ai/Trellis", ["v0.6.18"])
        calls: List[str] = []

        def fake_api(req, timeout=30):
            calls.append("{} {}".format(req.get_method(), req.full_url))
            if "page=2" not in req.full_url:
                return _FakeHttpResponse(
                    [{"number": 1, "state": "open", "body": "other"}],
                    headers={"Link": '<https://api.github.com/repos/o/r/issues?state=open&per_page=100&page=2>; rel="next"'},
                )
            return _FakeHttpResponse([{"number": 2, "state": "open", "body": "Body\n" + marker}])

        with mock.patch.object(uw, "fetch_remote_tags", return_value={"v0.6.17", "v0.6.18"}):
            with mock.patch.object(uw_io._API_OPENER, "open", side_effect=fake_api):
                code, out = self._run_main(["--baseline", str(baseline)])
        self.assertEqual(code, 0)
        self.assertIn("skipped (duplicate open issue #2)", out)
        self.assertEqual(len(calls), 2)
        self.assertTrue(all(c.startswith("GET ") for c in calls))

    def test_dry_run_and_pr_non_dedupe(self) -> None:
        mini_base = self._write_baseline([_entry("Tiger-zzZ/mini-trellis", "fake://m", MINI_NOTES, ["v0.4.0"], MINI_CHANGELOG)])

        def fake_head(req, timeout=30):
            if req.full_url.endswith("/v0.5.0-rc.1.md"):
                return _FakeHttpResponse(None, status=200)
            raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, io.BytesIO(b""))

        with mock.patch.object(uw, "fetch_remote_tags", return_value={"v0.4.0", "v0.5.0-rc.1", "v0.1.0"}):
            with mock.patch.object(uw_io._API_OPENER, "open") as m_api, mock.patch("urllib.request.urlopen", side_effect=fake_head):
                code, out = self._run_main(["--baseline", str(mini_base), "--dry-run"])
        self.assertEqual(code, 0)
        m_api.assert_not_called()
        self.assertIn("v0.5.0-rc.1: https://github.com/Tiger-zzZ/mini-trellis/blob/main/docs/releases/v0.5.0-rc.1.md", out)
        self.assertIn("v0.1.0: " + MINI_CHANGELOG, out)

        trellis_base = self._write_baseline([_entry("mindfold-ai/Trellis", "fake://t", TRELLIS_NOTES, ["v0.6.17"])])
        marker = uw.format_dedupe_marker("mindfold-ai/Trellis", ["v0.6.18"])
        posted: List[Dict[str, Any]] = []

        def fake_api(req, timeout=30):
            if req.get_method() == "GET":
                return _FakeHttpResponse([{"number": 5, "state": "open", "body": marker, "pull_request": {"url": "x"}}])
            posted.append(json.loads(req.data.decode("utf-8")))
            return _FakeHttpResponse({"number": 10, "state": "open", "html_url": "https://github.com/o/r/issues/10"})

        with mock.patch.object(uw, "fetch_remote_tags", return_value={"v0.6.17", "v0.6.18"}):
            with mock.patch.object(uw_io._API_OPENER, "open", side_effect=fake_api):
                code, _ = self._run_main(["--baseline", str(trellis_base)])
        self.assertEqual(code, 0)
        self.assertEqual(len(posted), 1)
        self.assertNotIn("labels", posted[0])

    def test_second_fetch_failure_blocks_writes_and_partial_post_recovers_on_rerun(self) -> None:
        baseline = self._write_baseline(
            [
                _entry("mindfold-ai/Trellis", "fake://t", TRELLIS_NOTES, ["v0.6.17"]),
                _entry("Tiger-zzZ/mini-trellis", "fake://m", "https://docs.example.invalid/{tag}", ["v0.4.0"]),
            ]
        )

        def fail_second_fetch(remote: str):
            if remote == "fake://t":
                return {"v0.6.17", "v0.6.18"}
            raise uw.WatchError("git ls-remote failed")

        with mock.patch.object(uw, "fetch_remote_tags", side_effect=fail_second_fetch):
            with mock.patch.object(uw_io._API_OPENER, "open") as m_api:
                with self.assertRaises(uw.WatchError):
                    self._run_main(["--baseline", str(baseline)])
        m_api.assert_not_called()

        server_issues: List[Dict[str, Any]] = []
        fail_second_post = [True]

        def ok_fetch(remote: str):
            return {"v0.6.17", "v0.6.18"} if remote == "fake://t" else {"v0.4.0", "v0.5.0-rc.1"}

        def fake_api(req, timeout=30):
            if req.get_method() == "GET":
                return _FakeHttpResponse(list(server_issues))
            body = json.loads(req.data.decode("utf-8"))
            if "mini-trellis" in body["title"] and fail_second_post[0]:
                fail_second_post[0] = False
                raise urllib.error.HTTPError(req.full_url, 500, "Server Error", {}, io.BytesIO(b'{"message":"boom"}'))
            num = 101 + len(server_issues)
            issue = {"number": num, "state": "open", "title": body["title"], "body": body["body"], "html_url": "u/{}".format(num)}
            server_issues.append(issue)
            return _FakeHttpResponse(issue)

        with mock.patch.object(uw, "fetch_remote_tags", side_effect=ok_fetch):
            with mock.patch.object(uw_io._API_OPENER, "open", side_effect=fake_api):
                with self.assertRaises(uw.WatchError):
                    self._run_main(["--baseline", str(baseline)])
                self.assertEqual(len(server_issues), 1)
                code, out = self._run_main(["--baseline", str(baseline)])
        self.assertEqual(code, 0)
        self.assertIn("skipped (duplicate open issue #101)", out)
        self.assertEqual(len(server_issues), 2)


class CliDryRunSubprocessTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = support.make_temp_dir()
        self.addCleanup(support.remove_temp_tree, self.temp_dir)
        self.repo_dir = self.temp_dir / "upstream-repo"
        self.repo_dir.mkdir()
        self._git("init", "-q")
        self._git("config", "user.name", "Test User")
        self._git("config", "user.email", "test@example.com")
        self._git("config", "core.autocrlf", "false")
        self._git("config", "commit.gpgsign", "false")
        (self.repo_dir / "README.md").write_text("seed\n", encoding="utf-8")
        self._git("add", "-A")
        self._git("commit", "-q", "-m", "initial")

    def _git(self, *args: str) -> None:
        res = subprocess.run(["git", *args], cwd=self.repo_dir, capture_output=True, check=False)
        if res.returncode != 0:
            raise AssertionError("git {} failed: {}".format(" ".join(args), res.stderr.decode("utf-8", "replace")))

    def test_cli_dry_run_unicode_under_cp1252_and_missing_remote_error(self) -> None:
        unicode_tag = "v0.6.18-中文"
        self._git("tag", "v0.6.17")
        self._git("tag", "-a", unicode_tag, "-m", "unicode tag")
        baseline = self.temp_dir / "baseline.json"
        baseline.write_text(json.dumps({"repositories": [_entry("example/upstream", str(self.repo_dir), "https://example.invalid/{tag}", ["v0.6.17"])]}), encoding="utf-8")
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "cp1252"
        ok = subprocess.run([sys.executable, str(SCRIPT_PATH), "--baseline", str(baseline), "--dry-run"], cwd=self.temp_dir, capture_output=True, env=env, check=False)
        self.assertEqual(ok.returncode, 0, ok.stderr.decode("utf-8", "replace"))
        out = ok.stdout.decode("utf-8")
        self.assertIn("example/upstream: 1 new tag(s): {}".format(unicode_tag), out)
        self.assertIn("Title: Upstream update: example/upstream {}".format(unicode_tag), out)
        self.assertIn("- {}: https://example.invalid/v0.6.18-%E4%B8%AD%E6%96%87".format(unicode_tag), out)

        bad_baseline = self.temp_dir / "bad.json"
        bad_baseline.write_text(
            json.dumps({"repositories": [_entry("example/missing", str(self.temp_dir / "nope"), "https://example.invalid/{tag}", [])]}),
            encoding="utf-8",
        )
        bad = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--baseline", str(bad_baseline), "--dry-run"],
            cwd=self.temp_dir,
            capture_output=True,
            check=False,
        )
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("git ls-remote failed", bad.stderr.decode("utf-8", "replace"))
        self.assertNotIn("no new tags", bad.stdout.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
