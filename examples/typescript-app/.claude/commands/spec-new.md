---
description: Draft a spec change (proposal, testable scenarios, tasks) before any code
argument-hint: <change-id> <what the change should achieve>
---

Create a spec change for: $ARGUMENTS

1. Read `specs/constitution.md`, the relevant `specs/current/*/spec.md` and the accepted ADRs
   in `docs/adr/` that touch this area. Ignore superseded ADRs.
2. Run `.maikit/scripts/maikit spec new <change-id>` (lowercase kebab-case id).
3. Fill `proposal.md`: why, what changes, out of scope, impact. If the motivation is unclear,
   ask the user instead of inventing one.
4. Fill `spec.md`: set `Capability:` and write requirements with GIVEN/WHEN/THEN scenarios.
   Each scenario must be checkable by one automated test.
5. Fill `tasks.md`: small tasks, each independently testable, ending with green tests and a
   task to update `specs/current/<capability>/spec.md`.
6. If the change needs a new architectural decision, draft it with `/adr-new` (status proposed).
7. Do not write production code. Stop and ask the user to review the change.
