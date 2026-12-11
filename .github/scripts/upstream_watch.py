#!/usr/bin/env python3
"""Check upstream repositories for unseen git tags and open GitHub reminder issues."""

import argparse
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from upstream_watch_core import (  # noqa: E402
    DEFAULT_BASELINE_PATH,
    REPO_NAME_RE,
    TITLE_MAX_LENGTH,
    WatchError,
    bytes_to_tag,
    find_duplicate_issue,
    find_unseen_tags,
    format_code_span,
    format_dedupe_marker,
    format_issue_body,
    format_issue_title,
    format_notes_url,
    format_tag_display,
    has_duplicate_issue,
    load_baseline,
    notes_check_url,
    parse_ls_remote_tags,
    tag_sort_key,
    tag_to_bytes,
)
from upstream_watch_io import (  # noqa: E402
    DEFAULT_API_BASE,
    _API_OPENER,
    _NoRedirectHandler,
    create_issue,
    fetch_remote_tags,
    list_open_issues,
    parse_next_link,
    resolve_tag_links,
    url_exists_public,
)

__all__ = [
    "DEFAULT_API_BASE",
    "DEFAULT_BASELINE_PATH",
    "TITLE_MAX_LENGTH",
    "WatchError",
    "_API_OPENER",
    "_NoRedirectHandler",
    "build_arg_parser",
    "bytes_to_tag",
    "create_issue",
    "fetch_remote_tags",
    "find_duplicate_issue",
    "find_unseen_tags",
    "format_code_span",
    "format_dedupe_marker",
    "format_issue_body",
    "format_issue_title",
    "format_notes_url",
    "format_tag_display",
    "has_duplicate_issue",
    "list_open_issues",
    "load_baseline",
    "main",
    "notes_check_url",
    "parse_ls_remote_tags",
    "parse_next_link",
    "plan_updates",
    "resolve_tag_links",
    "tag_sort_key",
    "tag_to_bytes",
    "url_exists_public",
]


def _configure_utf8_streams() -> None:
    """Ensure stdout and stderr emit UTF-8 even when redirected under narrow encodings."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def plan_updates(entries: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Fetch all upstream tags and resolve links before any GitHub issue call."""
    plans: List[Dict[str, Any]] = []
    for entry in entries:
        remote_tags = fetch_remote_tags(entry["remote"])
        unseen = find_unseen_tags(remote_tags, entry["seen_tags"])
        plan: Dict[str, Any] = {
            "repo": entry["repo"],
            "unseen_tags": unseen,
            "tag_links": [],
            "title": None,
            "body": None,
            "marker": None,
        }
        if unseen:
            tag_links = resolve_tag_links(unseen, entry["notes_url"], entry["changelog_url"])
            plan["tag_links"] = tag_links
            plan["title"] = format_issue_title(entry["repo"], unseen)
            plan["body"] = format_issue_body(entry["repo"], tag_links)
            plan["marker"] = format_dedupe_marker(entry["repo"], unseen)
        plans.append(plan)
    return plans


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Detect unseen upstream git tags and open GitHub reminder issues."
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        default=DEFAULT_BASELINE_PATH,
        help="Path to upstream-watch.json (default: ../upstream-watch.json relative to this script).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print detected updates, resolved links, and planned issue titles without writing issues.",
    )
    return parser


def _print_dry_run(plans: Sequence[Dict[str, Any]]) -> None:
    for plan in plans:
        repo = plan["repo"]
        unseen = plan["unseen_tags"]
        if not unseen:
            print("{}: no new tags".format(repo))
            continue
        display_tags = [format_tag_display(tag) for tag in unseen]
        print("{}: {} new tag(s): {}".format(repo, len(unseen), ", ".join(display_tags)))
        print("  Title: {}".format(plan["title"]))
        for tag, link in plan["tag_links"]:
            print("  - {}: {}".format(format_tag_display(tag), link))


def main(argv: Optional[Sequence[str]] = None) -> int:
    _configure_utf8_streams()
    args = build_arg_parser().parse_args(argv)

    token = ""
    target_repo = ""
    api_base = os.environ.get("GITHUB_API_URL", "").strip() or DEFAULT_API_BASE
    if not args.dry_run:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        target_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
        if not token:
            raise WatchError("GITHUB_TOKEN is required when running without --dry-run")
        if not target_repo or not REPO_NAME_RE.match(target_repo):
            raise WatchError("GITHUB_REPOSITORY ('owner/name') is required when running without --dry-run")

    entries = load_baseline(args.baseline)
    plans = plan_updates(entries)

    if args.dry_run:
        _print_dry_run(plans)
        return 0

    open_issues: Optional[List[Dict[str, Any]]] = None
    for plan in plans:
        repo = plan["repo"]
        if not plan["unseen_tags"]:
            print("{}: no new tags".format(repo))
            continue

        if open_issues is None:
            open_issues = list_open_issues(api_base, target_repo, token)

        duplicate = find_duplicate_issue(open_issues, plan["marker"])
        if duplicate is not None:
            print("{}: skipped (duplicate open issue #{})".format(repo, duplicate["number"]))
            continue

        created = create_issue(api_base, target_repo, token, plan["title"], plan["body"])
        open_issues.append(created)
        print("{}: opened issue #{} ({})".format(repo, created["number"], created.get("html_url", "")))
    return 0


if __name__ == "__main__":
    _configure_utf8_streams()
    try:
        sys.exit(main())
    except WatchError as exc:
        print("error: {}".format(exc), file=sys.stderr)
        sys.exit(1)
