---
name: tt-task
description: 在 .trellis/tasks/ 中创建任务文件 — Create a task file in .trellis/tasks/. Use for complex multi-step work (even within a single session) or work that likely won't finish in this session.
---

# Start a task

The task file tracks goal, acceptance criteria, progress, and decisions for complex multi-step work as well as cross-session handoffs. Because a new session has only this file, write it clearly enough to continue without this conversation.

1. Run `task new "<title>"`. It creates `.trellis/tasks/<date>-<slug>.md` with the sections Goal, Acceptance criteria, Done, Next, and Decisions.
2. Fill in Goal (one or two sentences) and Acceptance criteria (each checkable by a command, a test, or an observable behavior). If either is unclear, use `tt-brainstorm` first.
3. Write the first concrete step under Next.
4. Work in steps you can finish and verify one at a time. At the end of any intermediate turn that moves the task forward, follow `tt-continue` to keep the file current and record verified steps; when closing or abandoning the task, use `tt-finish` (which proposes `tt-review` to the user before closing).
