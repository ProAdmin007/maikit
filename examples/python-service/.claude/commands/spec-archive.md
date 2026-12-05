---
description: Merge a finished change into specs/current and archive it
argument-hint: <change-id>
---

Archive the finished spec change `specs/changes/$ARGUMENTS/`.

1. Confirm every task in `tasks.md` is `[x]` and the tests pass. If not, stop and report.
2. Read `Capability:` in `spec.md`. In `specs/current/<capability>/spec.md` (create it if
   needed): append ADDED requirements, replace MODIFIED ones, delete REMOVED ones. Keep the
   scenarios. Add `$ARGUMENTS` to its `## Changes` list.
3. Run `.maikit/scripts/maikit spec archive $ARGUMENTS` and fix whatever it reports.
4. Commit with `docs(specs): archive $ARGUMENTS` and the `Spec:` line.
