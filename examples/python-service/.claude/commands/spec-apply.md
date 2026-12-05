---
description: Implement a reviewed spec change task by task, test first
argument-hint: <change-id>
---

Implement the spec change `specs/changes/$ARGUMENTS/`.

1. Read `proposal.md`, `spec.md` and `tasks.md`, the constitution and the ADRs they link.
2. For each open task, in order:
   - write or extend a test for the scenario it covers and see it fail;
   - implement the smallest change that makes it pass, reusing existing code;
   - run the test command from AGENTS.md; fix failures, never weaken tests or checks;
   - mark the task `[x]` in `tasks.md`.
3. If the work would contradict an accepted ADR or the constitution, stop. Draft a new ADR
   with `/adr-new` and ask the user how to proceed.
4. Commit per task with Conventional Commits; the message includes
   `Spec: specs/changes/$ARGUMENTS`.
5. When all tasks are done, suggest `/spec-archive $ARGUMENTS`.
