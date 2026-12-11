"""Pure parsing, sorting, formatting, dedupe, and baseline validation for upstream watch."""

import hashlib
import json
import re
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple, Union

DEFAULT_BASELINE_PATH = Path(__file__).resolve().parent.parent / "upstream-watch.json"
TITLE_MAX_LENGTH = 200
SEMVER_TAG_RE = re.compile(r"^v?([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z.-]+))?$", re.ASCII)
REPO_NAME_RE = re.compile(r"^[^/\s]+/[^/\s]+$")
GIT_OID_BYTES_RE = re.compile(rb"^[0-9a-fA-F]{40}(?:[0-9a-fA-F]{24})?$")
GITHUB_BLOB_URL_RE = re.compile(r"^https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)$")
HEX_PAIR_RE = re.compile(r"\A(?:[0-9a-fA-F]{2})+\Z")


class WatchError(RuntimeError):
    """Raised when configuration, git inspection, or HTTP/GitHub API calls fail."""


def tag_to_bytes(tag: str) -> bytes:
    """Recover exact Git ref octets from an internal tag string."""
    return tag.encode("utf-8", errors="surrogateescape")


def bytes_to_tag(raw: bytes) -> str:
    """Decode exact Git ref octets losslessly into an internal tag string."""
    return raw.decode("utf-8", errors="surrogateescape")


def _has_non_utf8_bytes(tag: str) -> bool:
    return any(0xDC80 <= ord(ch) <= 0xDCFF for ch in tag)


def format_tag_display(tag: str) -> str:
    """Format a tag as valid Unicode, preserving normal UTF-8 and reversibly escaping raw bytes."""
    if not _has_non_utf8_bytes(tag):
        return tag
    parts: List[str] = []
    for ch in tag:
        code = ord(ch)
        if 0xDC80 <= code <= 0xDCFF:
            parts.append("\\x{:02x}".format(code - 0xDC00))
        elif ch == "\\":
            parts.append("\\\\")
        else:
            parts.append(ch)
    return "".join(parts)


def format_code_span(text: str) -> str:
    """Wrap text in a CommonMark-safe single code span regardless of embedded backticks."""
    runs = re.findall(r"`+", text)
    fence = "`" * (max((len(r) for r in runs), default=0) + 1)
    needs_pad = (
        text.startswith("`")
        or text.endswith("`")
        or (len(text) >= 2 and text.startswith(" ") and text.endswith(" ") and text.strip(" ") != "")
    )
    if needs_pad:
        return "{} {} {}".format(fence, text, fence)
    return "{}{}{}".format(fence, text, fence)


def parse_ls_remote_tags(output: Union[bytes, str]) -> Set[str]:
    """Parse `git ls-remote --tags` stdout using Git's byte-level LF/tab protocol.

    Preserves exact Git ref octets (including U+2028, trailing Unicode whitespace,
    and non-UTF-8 bytes), excludes peeled `^{}` records, and fails on malformed lines.
    """
    raw_output = output if isinstance(output, bytes) else tag_to_bytes(output)
    tags: Set[str] = set()
    for raw_line in raw_output.split(b"\n"):
        if raw_line.endswith(b"\r"):
            raw_line = raw_line[:-1]
        if raw_line == b"":
            continue
        if b"\t" not in raw_line:
            raise WatchError("Unexpected git ls-remote output line: {!r}".format(raw_line))
        oid, ref = raw_line.split(b"\t", 1)
        if not GIT_OID_BYTES_RE.match(oid):
            raise WatchError("Invalid object id in git ls-remote line: {!r}".format(raw_line))
        if not ref.startswith(b"refs/tags/"):
            raise WatchError("Unexpected non-tag ref in git ls-remote line: {!r}".format(raw_line))
        if ref.endswith(b"^{}"):
            continue
        name = ref[len(b"refs/tags/"):]
        if not name:
            raise WatchError("Empty tag name in git ls-remote line: {!r}".format(raw_line))
        tags.add(bytes_to_tag(name))
    return tags


def tag_sort_key(tag: str) -> Tuple[Any, ...]:
    """Return a version-aware sort key for `v?MAJOR.MINOR.PATCH[-pre]` tags.

    Prereleases sort before the release. Non-matching names sort after all
    version tags, ordered by exact ref bytes.
    """
    raw = tag_to_bytes(tag)
    match = SEMVER_TAG_RE.match(tag)
    if not match:
        return (1, 0, 0, 0, 0, (), raw)
    major = int(match.group(1))
    minor = int(match.group(2))
    patch = int(match.group(3))
    prerelease = match.group(4)
    if prerelease is None:
        return (0, major, minor, patch, 1, (), raw)
    pre_parts: List[Tuple[int, int, str]] = []
    for identifier in prerelease.split("."):
        if identifier.isdigit():
            pre_parts.append((0, int(identifier), ""))
        else:
            pre_parts.append((1, 0, identifier))
    return (0, major, minor, patch, 0, tuple(pre_parts), raw)


def find_unseen_tags(remote_tags: Iterable[str], seen_tags: Iterable[str]) -> List[str]:
    """Return remote tags not present in seen_tags, sorted with tag_sort_key."""
    unseen = set(remote_tags) - set(seen_tags)
    return sorted(unseen, key=tag_sort_key)


def format_notes_url(template: str, tag: str) -> str:
    """Substitute a tag into a release-notes URL template using byte-wise percent encoding."""
    encoded = urllib.parse.quote_from_bytes(tag_to_bytes(tag), safe=b"/-._~")
    return template.replace("{tag}", encoded)


def notes_check_url(notes_url: str) -> str:
    """Map a GitHub blob URL to its public raw.githubusercontent.com URL for HEAD checks."""
    match = GITHUB_BLOB_URL_RE.match(notes_url)
    if not match:
        return notes_url
    owner, repo, ref, rel_path = match.groups()
    return "https://raw.githubusercontent.com/{}/{}/{}/{}".format(owner, repo, ref, rel_path)


def format_dedupe_marker(repo: str, unseen_tags: Sequence[str]) -> str:
    """Build an unambiguous ASCII HTML comment marker from exact byte-sorted ref octets."""
    sorted_bytes = sorted({tag_to_bytes(tag) for tag in unseen_tags})
    canonical = json.dumps(
        {"repo": repo, "tags_hex": [raw.hex() for raw in sorted_bytes]},
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return "<!-- upstream-watch v1 repo={} sha256={} -->".format(repo, digest)


def format_issue_title(
    repo: str,
    unseen_tags: Sequence[str],
    max_length: int = TITLE_MAX_LENGTH,
) -> str:
    """Build the reminder issue title, truncating with `and N more` if needed."""
    ordered = [format_tag_display(tag) for tag in sorted(set(unseen_tags), key=tag_sort_key)]
    prefix = "Upstream update: {} ".format(repo)
    full = prefix + ", ".join(ordered)
    if len(full) <= max_length:
        return full

    for count in range(len(ordered) - 1, 0, -1):
        remaining = len(ordered) - count
        shown = ", ".join(ordered[:count])
        joiner = ", and " if count > 1 else " and "
        candidate = "{}{}{}{} more".format(prefix, shown, joiner, remaining)
        if len(candidate) <= max_length:
            return candidate

    fallback = "{}{} tags".format(prefix, len(ordered))
    return fallback if len(fallback) <= max_length else fallback[:max_length]


def format_issue_body(repo: str, tag_links: Sequence[Tuple[str, str]]) -> str:
    """Build the Markdown body for an upstream reminder issue from resolved (tag, url) pairs."""
    ordered = sorted(tag_links, key=lambda pair: tag_sort_key(pair[0]))
    tags = [tag for tag, _ in ordered]
    lines = ["New upstream tags detected in `{}`:".format(repo), ""]
    for tag, link in ordered:
        lines.append("- {} — {}".format(format_code_span(format_tag_display(tag)), link))
    lines.extend(
        [
            "",
            (
                "Evaluate these versions in a local session following the task file / "
                "`.trellis/spec/upstream-watch.md`, then advance `.github/upstream-watch.json`."
            ),
            "",
            format_dedupe_marker(repo, tags),
        ]
    )
    return "\n".join(lines) + "\n"


def find_duplicate_issue(
    open_issues: Sequence[Dict[str, Any]],
    marker: str,
) -> Optional[Dict[str, Any]]:
    """Return the first open non-PR issue whose body contains the exact marker."""
    for issue in open_issues:
        if "pull_request" in issue:
            continue
        if issue.get("state") != "open":
            continue
        body = issue.get("body") or ""
        if marker in body:
            return issue
    return None


def has_duplicate_issue(open_issues: Sequence[Dict[str, Any]], marker: str) -> bool:
    """Return True if an open non-PR issue already contains the exact dedupe marker."""
    return find_duplicate_issue(open_issues, marker) is not None


def load_baseline(path: Path) -> List[Dict[str, Any]]:
    """Load and validate the baseline JSON file."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise WatchError("Failed to read baseline {}: {}".format(path, exc)) from exc
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise WatchError("Invalid JSON in baseline {}: {}".format(path, exc)) from exc

    if not isinstance(data, dict) or not isinstance(data.get("repositories"), list):
        raise WatchError("Baseline {} must be a JSON object with a 'repositories' list".format(path))
    if not data["repositories"]:
        raise WatchError("Baseline {} has an empty 'repositories' list".format(path))

    return [_validate_repo_entry(item, idx) for idx, item in enumerate(data["repositories"])]


def _parse_seen_tag(item: Any, repo_index: int) -> str:
    if isinstance(item, str):
        if item == "" or any(0xD800 <= ord(ch) <= 0xDFFF for ch in item):
            raise WatchError(
                "Baseline repositories[{}].seen_tags strings must be non-empty valid Unicode".format(repo_index)
            )
        return item
    if isinstance(item, dict) and set(item.keys()) == {"raw_hex"}:
        raw_hex = item["raw_hex"]
        if isinstance(raw_hex, str) and HEX_PAIR_RE.fullmatch(raw_hex):
            return bytes_to_tag(bytes.fromhex(raw_hex))
    raise WatchError(
        "Baseline repositories[{}].seen_tags entries must be non-empty strings or {{'raw_hex': '...'}}".format(
            repo_index
        )
    )


def _validate_repo_entry(item: Any, index: int) -> Dict[str, Any]:
    if not isinstance(item, dict):
        raise WatchError("Baseline repositories[{}] must be an object".format(index))
    repo = item.get("repo")
    if not isinstance(repo, str) or not REPO_NAME_RE.match(repo):
        raise WatchError("Baseline repositories[{}].repo must be 'owner/name'".format(index))

    notes_url = item.get("notes_url")
    if not isinstance(notes_url, str) or "{tag}" not in notes_url:
        raise WatchError(
            "Baseline repositories[{}].notes_url must be a template containing '{{tag}}'".format(index)
        )

    remote = item.get("remote")
    if remote is None:
        remote = "https://github.com/{}.git".format(repo)
    elif not isinstance(remote, str) or not remote.strip():
        raise WatchError("Baseline repositories[{}].remote must be a non-empty string".format(index))

    changelog_url = item.get("changelog_url")
    if changelog_url is not None and (not isinstance(changelog_url, str) or not changelog_url.strip()):
        raise WatchError(
            "Baseline repositories[{}].changelog_url must be a non-empty string when set".format(index)
        )

    seen_tags = item.get("seen_tags")
    if not isinstance(seen_tags, list):
        raise WatchError("Baseline repositories[{}].seen_tags must be a list".format(index))

    return {
        "repo": repo,
        "remote": remote,
        "notes_url": notes_url,
        "changelog_url": changelog_url,
        "seen_tags": [_parse_seen_tag(tag, index) for tag in seen_tags],
    }
