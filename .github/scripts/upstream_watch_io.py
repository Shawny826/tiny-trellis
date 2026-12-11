"""Git subprocess and HTTP/GitHub REST boundary for upstream watch."""

import json
import os
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from upstream_watch_core import (
    WatchError,
    format_notes_url,
    notes_check_url,
    parse_ls_remote_tags,
)

DEFAULT_API_BASE = "https://api.github.com"
NEXT_LINK_RE = re.compile(r'<([^>]+)>\s*;\s*rel="next"')
USER_AGENT = "tiny-trellis-upstream-watch"


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject HTTP redirects on authenticated GitHub API requests."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_API_OPENER = urllib.request.build_opener(_NoRedirectHandler())


def fetch_remote_tags(remote: str) -> Set[str]:
    """Run `git ls-remote --tags <remote>` without GITHUB_TOKEN and return exact tag names."""
    env = dict(os.environ)
    env.pop("GITHUB_TOKEN", None)
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        completed = subprocess.run(
            ["git", "ls-remote", "--tags", remote],
            capture_output=True,
            env=env,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise WatchError("git ls-remote failed for {}: {}".format(remote, exc)) from exc

    if completed.returncode != 0:
        stderr = completed.stderr.decode("utf-8", errors="replace").strip()
        stdout = completed.stdout.decode("utf-8", errors="replace").strip()
        detail = stderr or stdout or "no error output"
        raise WatchError(
            "git ls-remote failed for {} (exit {}): {}".format(remote, completed.returncode, detail)
        )
    return parse_ls_remote_tags(completed.stdout)


def url_exists_public(url: str) -> bool:
    """Check whether a public URL exists via unauthenticated HTTP HEAD.

    Returns True on 2xx, False strictly on HTTP 404, and raises WatchError on any
    other HTTP status or transport failure.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status = response.getcode()
            if isinstance(status, int) and 200 <= status < 300:
                return True
            raise WatchError("Release-note lookup HEAD {} returned unexpected status {}".format(url, status))
    except urllib.error.HTTPError as exc:
        try:
            if exc.code == 404:
                return False
            raise WatchError(
                "Release-note lookup HEAD {} failed ({} {})".format(url, exc.code, exc.reason)
            ) from exc
        finally:
            exc.close()
    except urllib.error.URLError as exc:
        raise WatchError("Release-note lookup HEAD {} failed: {}".format(url, exc.reason)) from exc


def resolve_tag_links(
    unseen_tags: Sequence[str],
    notes_url: str,
    changelog_url: Optional[str],
) -> List[Tuple[str, str]]:
    """Resolve the release-note link for each tag.

    When changelog_url is configured, probe each per-tag release-note URL via a
    public HEAD request and use changelog_url strictly on HTTP 404.
    """
    resolved: List[Tuple[str, str]] = []
    for tag in unseen_tags:
        candidate = format_notes_url(notes_url, tag)
        if changelog_url:
            exists = url_exists_public(notes_check_url(candidate))
            resolved.append((tag, candidate if exists else changelog_url))
        else:
            resolved.append((tag, candidate))
    return resolved


def parse_next_link(link_header: Optional[str]) -> Optional[str]:
    """Extract the `rel="next"` URL from a GitHub REST Link header, if present."""
    if not link_header:
        return None
    match = NEXT_LINK_RE.search(link_header)
    return match.group(1) if match else None


def _api_request(
    method: str,
    url: str,
    token: str,
    payload: Optional[Dict[str, Any]] = None,
) -> Tuple[Any, Dict[str, str]]:
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer {}".format(token),
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": USER_AGENT,
    }
    data: Optional[bytes] = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with _API_OPENER.open(request, timeout=30) as response:
            status = response.getcode()
            if not isinstance(status, int) or not (200 <= status < 300):
                raise WatchError(
                    "GitHub API {} {} returned unexpected status {}".format(method, url, status)
                )
            raw = response.read().decode("utf-8")
            resp_headers = {k.lower(): v for k, v in response.headers.items()}
    except urllib.error.HTTPError as exc:
        detail = ""
        location = exc.headers.get("Location") if exc.headers else None
        try:
            detail = exc.read().decode("utf-8", errors="replace").strip()
        except OSError:
            detail = ""
        finally:
            exc.close()
        if location and exc.code in (301, 302, 303, 307, 308):
            raise WatchError(
                "GitHub API {} {} redirected ({} {} -> {}); redirects are rejected".format(
                    method, url, exc.code, exc.reason, location
                )
            ) from exc
        raise WatchError(
            "GitHub API {} {} failed ({} {}): {}".format(
                method, url, exc.code, exc.reason, detail or "empty body"
            )
        ) from exc
    except urllib.error.URLError as exc:
        raise WatchError("GitHub API {} {} failed: {}".format(method, url, exc.reason)) from exc

    try:
        parsed = json.loads(raw)
    except ValueError as exc:
        raise WatchError("GitHub API {} {} returned invalid JSON: {}".format(method, url, exc)) from exc
    return parsed, resp_headers


def _same_origin(url: str, api_base: str) -> bool:
    left = urllib.parse.urlparse(url)
    right = urllib.parse.urlparse(api_base)
    return left.scheme == right.scheme and left.netloc == right.netloc


def list_open_issues(api_base: str, target_repo: str, token: str) -> List[Dict[str, Any]]:
    """Fetch all pages of open issues (excluding PRs) for target_repo."""
    base = api_base.rstrip("/")
    url: Optional[str] = "{}/repos/{}/issues?state=open&per_page=100".format(base, target_repo)
    issues: List[Dict[str, Any]] = []
    seen_urls: Set[str] = set()

    while url:
        if url in seen_urls:
            raise WatchError("Pagination cycle detected while listing issues at {}".format(url))
        seen_urls.add(url)
        if not _same_origin(url, base):
            raise WatchError("Refusing to follow cross-origin pagination link: {}".format(url))
        page, headers = _api_request("GET", url, token)
        if not isinstance(page, list):
            raise WatchError("Unexpected response when listing issues from {}".format(url))
        for item in page:
            if not isinstance(item, dict):
                raise WatchError("Unexpected non-object issue item from {}".format(url))
            if "pull_request" not in item:
                issues.append(item)
        url = parse_next_link(headers.get("link"))

    return issues


def create_issue(
    api_base: str,
    target_repo: str,
    token: str,
    title: str,
    body: str,
) -> Dict[str, Any]:
    """Create a GitHub issue in target_repo (no labels set)."""
    url = "{}/repos/{}/issues".format(api_base.rstrip("/"), target_repo)
    created, _ = _api_request("POST", url, token, payload={"title": title, "body": body})
    if not isinstance(created, dict) or not isinstance(created.get("number"), int):
        raise WatchError("Unexpected response when creating issue at {}".format(url))
    return created
