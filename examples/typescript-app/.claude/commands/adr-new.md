---
description: Propose an Architecture Decision Record instead of deviating silently
argument-hint: <decision title> [--supersedes N]
---

Draft an ADR for: $ARGUMENTS

1. Read the accepted ADRs in `docs/adr/` and the constitution. If an accepted ADR already
   covers this, say so and stop.
2. Run `.maikit/scripts/maikit adr new "<title>"` (add `--supersedes N` when replacing ADR-N).
3. Fill Context (forces and constraints, with links), Decision ("We will ..."), and
   Consequences (what gets easier or harder, which test or check enforces it). List the
   options you considered and why they lost.
4. Leave the status `proposed`. Only humans accept ADRs. When an ADR is accepted that
   supersedes another, the old one gets `Status: superseded` and `Superseded by:`.
5. Run `.maikit/scripts/check-adr.sh` and fix what it reports.
