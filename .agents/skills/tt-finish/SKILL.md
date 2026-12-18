---
name: tt-finish
description: 收尾已完成改动或关闭/放弃任务 — Wrap up completed work or close or abandon a task. Use when a change is ready to finish, when a task's acceptance criteria are met, or when the user asks to finish, wrap up, or abandon work.
---

# Finish work or close a task

`finish` runs project checks, runs your verification command, and appends one entry to `.trellis/workspace/`. It records the snapshot and commit hash — it does not run `git commit` or `git push`.

## Before running `finish`
1. Run `status` to see unrecorded changes and active tasks. If there is no active task and nothing has changed since the last `finish`, tell the user there is nothing to record and stop.
2. Check whether the change needs `tt-record` (a confirmed rule or reusable fix lesson).
3. For a small change with no task file, `tt-review` is needed only for high-risk changes (public interface, data migration, security, bulk deletion) or when the user asks for one. Complete `tt-record` and any review fixes before running `finish`.

## If an active task applies
If more than one task is active and it is unclear which one you are finishing, ask the user.
- **All acceptance criteria met**: verify each criterion against the code first.
  1. **Always propose `tt-review` to the user before closing the task** (unless an independent review already covered the final changes): state the task and change scope briefly, recommend running `tt-review`, and ask whether to run `tt-review` now or skip it and finish with `--review self`. Wait for the user's answer.
  2. If the user approves `tt-review`, run `tt-review` (including any fixes and re-verification) before closing the task, then update Done, Next, and Decisions, run `task close <file name>`, and run `finish --task <file name>` with `--review independent`.
  3. If the user declines `tt-review`, update Done, Next, and Decisions, run `task close <file name>`, and run `finish --task <file name>` with `--review self --review-waived "<user's confirmation or reason>"`.
- **Abandoning the task**: write why under Decisions in the task file, run `task close <file name>`, then run `finish --task <file name>` with `--review self --review-waived "<why abandoned without review>"` (or `--review independent` if reviewed; use `--no-verify "<why>"` if no code change needs verification).
- **Criteria still open and the user did not ask to abandon**: state which criteria remain, and ask whether to keep the task active (updating Done, Next, and Decisions, and running `finish` if there are verified changes — with `--task <file name>` when multiple tasks are active) or abandon and close it now.

## Run `finish`
1. Run `finish --reason "<why this change>" --verify "<command that shows it works>" --review self|independent`. Pass `--task <file name>` whenever this change belongs to a task, including when that task is the only active one. Without `--task`, `finish` links a task only when exactly one active task file changed in this interval, or when this interval closes exactly one task and changes no active task file.
2. Closing a task with `--review self` requires `--review-waived "<reason>"` — `finish` refuses to record the close without it, and rejects `--review-waived` when `--review independent` is used.
3. Use `--no-verify "<why>"` only when nothing is executable, such as a docs-only change or closing a task with no code changes.
4. If `finish` fails, fix the cause and run it again; never weaken a check or verification command to hide a failure.
5. State the result to the user in one short line.
