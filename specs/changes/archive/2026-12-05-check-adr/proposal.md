# Proposal: check-adr

- Created: 2026-12-05
- Related: ADR-0006

## Why

Agents keep applying ADRs that were replaced, because nothing marks them as stale or
points to the successor. ADR folders also collect files without status, duplicate
numbers and gaps, which makes "the current decision" ambiguous for humans too.

## What changes

- `check-adr.sh`: status present and valid, date present, heading matches file number,
  superseded ADRs point to an existing accepted successor that links back, accepted
  successors force the old ADR to `superseded`, numbering without gaps or duplicates,
  and AGENTS.md / constitution / current specs never point to a superseded ADR.
- `maikit adr new "<title>" [--supersedes N]` creates the next proposed ADR.
- MADR front matter and `Status: superseded by ADR-N` are understood, for existing repos.

## Out of scope

- Rendering ADR indexes or graphs.

## Impact

New module `maikit.adr`; `[adr] statuses` config key.
