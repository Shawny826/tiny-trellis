"""Unit tests for upstream-watch pure logic, encoding, link resolution, and baseline."""

import hashlib
import importlib.util
import io
import json
import os
import subprocess
import unittest
import urllib.error
from pathlib import Path
from typing import Any, Dict
from unittest import mock

import support

SCRIPT_PATH = support.SOURCE_ROOT / ".github" / "scripts" / "upstream_watch.py"
BASELINE_PATH = support.SOURCE_ROOT / ".github" / "upstream-watch.json"
WORKFLOW_PATH = support.SOURCE_ROOT / ".github" / "workflows" / "upstream-watch.yml"


def _load_module():
    spec = importlib.util.spec_from_file_location("upstream_watch", SCRIPT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load spec for {}".format(SCRIPT_PATH))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


uw = _load_module()
import upstream_watch_io as uw_io  # noqa: E402


class _FakeHeadResponse:
    def __init__(self, status: int = 200) -> None:
        self._status = status

    def getcode(self) -> int:
        return self._status

    def __enter__(self) -> "_FakeHeadResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False


class LsRemoteAndEncodingTest(unittest.TestCase):
    def test_parse_ls_remote_tags_preserves_unicode_and_non_utf8_bytes(self) -> None:
        oid = b"a" * 40
        oid2 = b"b" * 40
        sample = b"\n".join(
            [
                oid + b"\trefs/tags/mini-trellis-v0.3.2",
                oid2 + b"\trefs/tags/mini-trellis-v0.3.2^{}",
                oid + b"\trefs/tags/v1.0.0\xe2\x80\xa8beta",
                oid + b"\trefs/tags/v1.0.0\xc2\xa0",
                oid + b"\trefs/tags/v1.0.0\xe3\x80\x80",
                oid + b"\trefs/tags/v1.0-\xff",
                oid + b"\trefs/tags/v1.0-\xfe",
                oid + b"\trefs/tags/v1.0-\\xff",
                b"",
            ]
        )
        parsed = uw.parse_ls_remote_tags(sample)
        raw_ff = uw.bytes_to_tag(b"v1.0-\xff")
        raw_fe = uw.bytes_to_tag(b"v1.0-\xfe")
        self.assertEqual(
            parsed,
            {
                "mini-trellis-v0.3.2",
                "v1.0.0\u2028beta",
                "v1.0.0\u00a0",
                "v1.0.0\u3000",
                raw_ff,
                raw_fe,
                "v1.0-\\xff",
            },
        )
        # Reversible valid-Unicode display and byte-wise percent encoding.
        self.assertEqual(uw.format_tag_display("v1.0.0-中文"), "v1.0.0-中文")
        self.assertEqual(uw.format_tag_display(raw_ff), "v1.0-\\xff")
        self.assertEqual(uw.format_tag_display(uw.bytes_to_tag(b"v1.0-\\\xff")), "v1.0-\\\\\\xff")
        self.assertEqual(
            uw.format_notes_url("https://example.invalid/{tag}", raw_ff),
            "https://example.invalid/v1.0-%FF",
        )
        # Distinct markers for raw bytes vs literal UTF-8 escape.
        self.assertNotEqual(
            uw.format_dedupe_marker("o/r", [raw_ff]),
            uw.format_dedupe_marker("o/r", ["v1.0-\\xff"]),
        )
        self.assertNotEqual(
            uw.format_dedupe_marker("o/r", [raw_ff]),
            uw.format_dedupe_marker("o/r", [raw_fe]),
        )

    def test_baseline_raw_hex_matches_exact_non_utf8_ref_without_conflation(self) -> None:
        temp_dir = support.make_temp_dir()
        self.addCleanup(support.remove_temp_tree, temp_dir)
        raw_ff = uw.bytes_to_tag(b"v1.0-\xff")
        raw_fe = uw.bytes_to_tag(b"v1.0-\xfe")
        path = temp_dir / "b.json"
        path.write_text(
            json.dumps(
                {
                    "repositories": [
                        {
                            "repo": "o/r",
                            "notes_url": "https://example.invalid/{tag}",
                            "seen_tags": ["v0.1.0", {"raw_hex": b"v1.0-\xff".hex()}],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        entries = uw.load_baseline(path)
        unseen = uw.find_unseen_tags({"v0.1.0", raw_ff, raw_fe, "v1.0-\\xff"}, entries[0]["seen_tags"])
        self.assertEqual(unseen, ["v1.0-\\xff", raw_fe])

        for bad_entry in (["\ud800"], [{"raw_hex": "a\n"}]):
            bad_path = temp_dir / "bad.json"
            bad_path.write_text(
                json.dumps({"repositories": [{"repo": "o/r", "notes_url": "https://example.invalid/{tag}", "seen_tags": bad_entry}]}),
                encoding="utf-8",
            )
            with self.assertRaises(uw.WatchError):
                uw.load_baseline(bad_path)

    def test_parse_ls_remote_tags_rejects_malformed_lines(self) -> None:
        bad_inputs = [
            "not-a-tab-line\n",
            "zzzz\trefs/tags/v0.1.0\n",
            "{}\trefs/heads/main\n".format("a" * 40),
            "{}\trefs/tags/\n".format("a" * 40),
            "   \n",
        ]
        for bad in bad_inputs:
            with self.assertRaises(uw.WatchError):
                uw.parse_ls_remote_tags(bad)

    def test_tag_sort_key_and_unseen_detection(self) -> None:
        unsorted = [
            "zebra-tag", "v0.6.17", "v0.6.9", "v0.6.0", "v0.6.0-rc.0",
            "v0.6.0-beta.10", "v0.6.0-beta.2", "mini-trellis-v0.3.2", "v0.7.0-beta.0", "0.5.0",
        ]
        self.assertEqual(
            sorted(unsorted, key=uw.tag_sort_key),
            [
                "0.5.0", "v0.6.0-beta.2", "v0.6.0-beta.10", "v0.6.0-rc.0", "v0.6.0",
                "v0.6.9", "v0.6.17", "v0.7.0-beta.0", "mini-trellis-v0.3.2", "zebra-tag",
            ],
        )
        self.assertEqual(
            uw.find_unseen_tags({"v0.6.17", "v0.6.18", "v0.7.0-beta.4"}, ["v0.6.17", "v0.7.0-beta.4"]),
            ["v0.6.18"],
        )
        self.assertEqual(
            uw.find_unseen_tags({"v0.4.0", "v0.5.0-rc.1", "cli-v1.0.0"}, ["v0.4.0"]),
            ["v0.5.0-rc.1", "cli-v1.0.0"],
        )


class MarkerAndFormattingTest(unittest.TestCase):
    def test_dedupe_marker_order_invariant_and_unambiguous(self) -> None:
        m1 = uw.format_dedupe_marker("owner/repo", ["v0.5.0-rc.1", "v0.4.1"])
        m2 = uw.format_dedupe_marker("owner/repo", ["v0.4.1", "v0.5.0-rc.1", "v0.4.1"])
        self.assertEqual(m1, m2)
        self.assertNotEqual(
            uw.format_dedupe_marker("owner/repo", ["a,b"]),
            uw.format_dedupe_marker("owner/repo", ["a", "b"]),
        )
        self.assertNotEqual(
            uw.format_dedupe_marker("owner/repo", ["a", "b"]),
            uw.format_dedupe_marker("other/repo", ["a", "b"]),
        )
        sneaky = uw.format_dedupe_marker("owner/repo", ["v1.0.0-->bad"])
        self.assertEqual(sneaky.count("-->"), 1)

        # Canonical byte-sorted marker is independent of display order and Unicode version (Kawi U+11F51).
        kawi_tag = "v1.0.\U00011f51"
        self.assertEqual(sorted([kawi_tag, "v2.0.0"], key=uw.tag_sort_key), ["v2.0.0", kawi_tag])
        expected_hex = [raw.hex() for raw in sorted([b"v2.0.0", kawi_tag.encode("utf-8")])]
        expected_digest = hashlib.sha256(
            json.dumps(
                {"repo": "owner/repo", "tags_hex": expected_hex},
                ensure_ascii=True,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()
        expected_marker = "<!-- upstream-watch v1 repo=owner/repo sha256={} -->".format(expected_digest)
        self.assertEqual(uw.format_dedupe_marker("owner/repo", ["v2.0.0", kawi_tag]), expected_marker)
        self.assertEqual(uw.format_dedupe_marker("owner/repo", [kawi_tag, "v2.0.0"]), expected_marker)

    def test_duplicate_detection_checks_open_non_pr_exact_marker(self) -> None:
        marker = uw.format_dedupe_marker("Tiger-zzZ/mini-trellis", ["v0.5.0-rc.1", "v0.4.1"])
        self.assertFalse(uw.has_duplicate_issue([{"number": 1, "state": "open", "body": marker, "pull_request": {}}], marker))
        self.assertFalse(uw.has_duplicate_issue([{"number": 2, "state": "closed", "body": marker}], marker))
        open_match = [{"number": 3, "state": "open", "body": "Notes\n\n" + marker + "\n"}]
        self.assertTrue(uw.has_duplicate_issue(open_match, marker))
        self.assertFalse(uw.has_duplicate_issue(open_match, uw.format_dedupe_marker("Tiger-zzZ/mini-trellis", ["v0.4.1"])))

    def test_title_truncation_and_backtick_safe_code_spans(self) -> None:
        many_tags = ["v0.6.{}".format(i) for i in range(1, 45)]
        title = uw.format_issue_title("mindfold-ai/Trellis", many_tags)
        self.assertLessEqual(len(title), 200)
        self.assertRegex(title, r"and \d+ more$")

        self.assertEqual(uw.format_code_span("v0.6.18"), "`v0.6.18`")
        self.assertEqual(uw.format_code_span("v1.0`a"), "``v1.0`a``")
        self.assertEqual(uw.format_code_span("`v1.0`"), "`` `v1.0` ``")
        self.assertEqual(uw.format_code_span("v1.0``b"), "```v1.0``b```")

        body = uw.format_issue_body(
            "owner/repo",
            [("`v1.0`", "https://example.invalid/1"), ("v1.0`a", "https://example.invalid/2")],
        )
        self.assertIn("- `` `v1.0` `` — https://example.invalid/1", body)
        self.assertIn("- ``v1.0`a`` — https://example.invalid/2", body)
        self.assertIn(".trellis/spec/upstream-watch.md", body)
        # Ensure body encodes strictly as UTF-8 (valid JSON API payload).
        json.dumps({"title": title, "body": body}).encode("utf-8")


class LinkResolutionAndConfigTest(unittest.TestCase):
    def test_resolve_tag_links_trellis_no_probe_and_mini_200_404_error(self) -> None:
        with mock.patch("urllib.request.urlopen") as m_open:
            links = uw.resolve_tag_links(["v0.6.18"], "https://docs.trytrellis.app/changelog/{tag}", None)
        m_open.assert_not_called()
        self.assertEqual(links, [("v0.6.18", "https://docs.trytrellis.app/changelog/v0.6.18")])

        notes_tpl = "https://github.com/Tiger-zzZ/mini-trellis/blob/main/docs/releases/{tag}.md"
        changelog = "https://github.com/Tiger-zzZ/mini-trellis/blob/main/CHANGELOG.md"

        def fake_head(req, timeout=30):
            self.assertEqual(req.get_method(), "HEAD")
            self.assertNotIn("Authorization", req.headers)
            if req.full_url.endswith("/v0.5.0-rc.1.md"):
                return _FakeHeadResponse(200)
            raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, io.BytesIO(b""))

        with mock.patch("urllib.request.urlopen", side_effect=fake_head):
            links = uw.resolve_tag_links(["v0.5.0-rc.1", "mini-trellis-v0.3.2"], notes_tpl, changelog)
        self.assertEqual(
            links,
            [
                ("v0.5.0-rc.1", "https://github.com/Tiger-zzZ/mini-trellis/blob/main/docs/releases/v0.5.0-rc.1.md"),
                ("mini-trellis-v0.3.2", changelog),
            ],
        )

        err_503 = urllib.error.HTTPError("https://raw.githubusercontent.com/x", 503, "Unavailable", {}, io.BytesIO(b""))
        with mock.patch("urllib.request.urlopen", side_effect=err_503):
            with self.assertRaises(uw.WatchError):
                uw.resolve_tag_links(["v0.5.0-rc.1"], notes_tpl, changelog)
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("dns fail")):
            with self.assertRaises(uw.WatchError):
                uw.resolve_tag_links(["v0.5.0-rc.1"], notes_tpl, changelog)

    def test_seeded_baseline_and_workflow_security_controls(self) -> None:
        entries = uw.load_baseline(BASELINE_PATH)
        by_repo = {entry["repo"]: entry for entry in entries}
        trellis = by_repo["mindfold-ai/Trellis"]
        mini = by_repo["Tiger-zzZ/mini-trellis"]
        self.assertEqual(trellis["seen_tags"], sorted(set(trellis["seen_tags"]), key=uw.tag_sort_key))
        self.assertIn("v0.6.17", trellis["seen_tags"])
        self.assertIn("v0.7.0-beta.4", trellis["seen_tags"])
        self.assertEqual(mini["seen_tags"], sorted(set(mini["seen_tags"]), key=uw.tag_sort_key))
        self.assertIn("v0.4.0", mini["seen_tags"])
        self.assertIn("mini-trellis-v0.3.2", mini["seen_tags"])

        workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("contents: read", workflow)
        self.assertIn("issues: write", workflow)
        self.assertIn("cancel-in-progress: false", workflow)

    def test_fetch_remote_tags_strips_github_token_and_preserves_raw_bytes(self) -> None:
        captured: Dict[str, Any] = {}
        raw_stdout = (b"a" * 40) + b"\trefs/tags/v1.0-\xff\n"

        def fake_run(cmd, **kwargs):
            captured["env"] = kwargs["env"]
            return subprocess.CompletedProcess(cmd, 0, stdout=raw_stdout, stderr=b"")

        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "secret-tok", "PATH": os.environ.get("PATH", "")}, clear=True):
            with mock.patch.object(uw_io.subprocess, "run", side_effect=fake_run):
                tags = uw.fetch_remote_tags("https://example.invalid/repo.git")
        self.assertNotIn("GITHUB_TOKEN", captured["env"])
        self.assertEqual(captured["env"]["GIT_TERMINAL_PROMPT"], "0")
        self.assertEqual(tags, {uw.bytes_to_tag(b"v1.0-\xff")})


if __name__ == "__main__":
    unittest.main()
