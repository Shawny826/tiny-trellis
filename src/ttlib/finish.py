"""The finish command: checks, verification, and one journal entry."""
from __future__ import annotations

import datetime
import subprocess
import sys
from dataclasses import dataclass

from .checks import all_passed, describe_failures, run_checks, summarize
from .errors import TinyError
from .journal import Entry, append_entry, render
from .project import Project, developer_slug, git, load_local
from .snapshot import Snapshot, changed_files, has_uncommitted, take_snapshot
from .state import load_baseline, load_state, record_baseline
from .tasks import active_tasks, closed_tasks_in, find_task, is_closed

VERIFY_TIMEOUT_SECONDS = 1800
FAILURE_TAIL_LINES = 40


@dataclass(frozen=True)
class FinishOptions:
    reason: str
    verify: str | None
    no_verify: str | None
    review: str
    task: str | None
    review_waived: str | None = None


def finish(project: Project, options: FinishOptions) -> int:
    reason = _one_line(options.reason, "--reason")
    review_waived = _validate_review_waived(options)
    developer = developer_slug(project)
    state = load_state(project)
    base = load_baseline(project, state)
    current = take_snapshot(project.root)
    if current.key == base.key:
        raise TinyError("nothing has changed since the last finish, so there is nothing to record")
    files = changed_files(base, current)
    task_rel = _task_for(project, options.task, files)
    _require_task_close_review(project, options, files, review_waived)
    results = run_checks(project, files)
    if not all_passed(results):
        print("Project checks failed; nothing was recorded.\n" + describe_failures(results),
              file=sys.stderr)
        return 1
    verification = _verify(project, options)
    if verification is None:
        return 1
    entry = Entry(
        when=datetime.datetime.now(),
        reason=reason,
        changed=files,
        verification=verification,
        checks=summarize(results),
        review=_review_line(options.review, review_waived),
        task=task_rel,
        commit=_commit_line(project, current),
    )
    path = append_entry(project, developer, render(entry))
    record_baseline(project, state, take_snapshot(project.root))
    print(f"Recorded in {project.relative(path)}.")
    return 0


def _validate_review_waived(options: FinishOptions) -> str | None:
    if options.review_waived is None:
        return None
    if options.review != "self":
        raise TinyError("--review-waived cannot be used with --review independent")
    return _one_line(options.review_waived, "--review-waived")


def _require_task_close_review(
    project: Project,
    options: FinishOptions,
    changed: list,
    review_waived: str | None,
) -> None:
    if options.review != "self" or review_waived is not None:
        return
    closing = _closing_tasks(project, options.task, changed)
    if not closing:
        return
    names = ", ".join(project.relative(path) for path in closing)
    raise TinyError(
        f"closing task ({names}) with --review self requires --review-waived \"<reason>\"; "
        "ask the user whether to run `tt-review` first, or run `tt-review` and pass "
        "--review independent"
    )


def _closing_tasks(project: Project, name: str | None, changed: list) -> list:
    closing = list(closed_tasks_in(project, changed))
    if name is not None:
        explicit = find_task(project, name)
        if is_closed(explicit) and explicit not in closing:
            closing.append(explicit)
    return closing


def _review_line(review: str, review_waived: str | None) -> str:
    if review_waived is not None:
        return f"{review} — waived: {review_waived}"
    return review


def _verify(project: Project, options: FinishOptions) -> str | None:
    """Journal text for the verification, or None after reporting a failed command."""
    if options.no_verify is not None:
        return "none — " + _one_line(options.no_verify, "--no-verify")
    command = _one_line(options.verify or "", "--verify")
    shell = load_local(project)["shell"]["argv"]
    completed = subprocess.run(
        [*shell, command],
        cwd=project.root,
        capture_output=True,
        timeout=VERIFY_TIMEOUT_SECONDS,
    )
    output = (completed.stdout + completed.stderr).decode("utf-8", "replace")
    lines = [line for line in output.splitlines() if line.strip()]
    if completed.returncode != 0:
        tail = "\n".join(lines[-FAILURE_TAIL_LINES:])
        print(f"The verify command exited with {completed.returncode}; nothing was recorded.\n"
              f"{tail}", file=sys.stderr)
        return None
    last = lines[-1].strip() if lines else "no output"
    return f"`{command}` — exit 0 — {last}"


def _task_for(project: Project, name: str | None, changed: list) -> str | None:
    if name is not None:
        return project.relative(find_task(project, name))
    tasks = active_tasks(project)
    closed = closed_tasks_in(project, changed)
    changed_set = set(changed)
    touched_active = [path for path in tasks if project.relative(path) in changed_set]
    if closed:
        if len(closed) == 1 and not touched_active:
            return project.relative(closed[0])
        return None
    if len(touched_active) == 1:
        return project.relative(touched_active[0])
    return None


def _commit_line(project: Project, snapshot: Snapshot) -> str:
    head = git(project.root, "rev-parse", "--short", "HEAD").strip()
    if has_uncommitted(project.root, snapshot):
        return f"{head} (with uncommitted changes)"
    return head


def _one_line(text: str, option: str) -> str:
    clean = text.strip()
    if not clean:
        raise TinyError(f"{option} needs a value")
    if "\n" in clean or "\r" in clean:
        raise TinyError(f"{option} must be a single line")
    return clean
