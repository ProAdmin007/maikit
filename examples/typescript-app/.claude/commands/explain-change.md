---
description: Summarize the current change for a human reviewer, to build understanding
argument-hint: [base branch, default main]
---

Prepare a reviewer briefing for the changes on this branch compared to the base branch
`$ARGUMENTS` (use `main` when empty). Use `git diff` and `git log` against the merge base.

Write, in plain language and at most one screen:

1. **Intent**: what the change is for, quoting the linked spec (`specs/...`) or ADR. If no
   spec, ADR or quick path is linked, say so explicitly; do not invent a rationale.
2. **Map**: which files changed and how each relates to a spec scenario or task; which tests
   prove which scenario.
3. **Where to look first**: the two or three places with the most risk.
4. **Risk check**: swallowed or broadened error handling, new dependencies, crossed
   architecture boundaries, duplicated logic, weakened tests or checks, security-relevant code.
5. **Questions for the author** that a reviewer should be able to get answered.

End with a reminder that the PR's "What and why" section must be written by the author in
their own words; do not write it for them.
