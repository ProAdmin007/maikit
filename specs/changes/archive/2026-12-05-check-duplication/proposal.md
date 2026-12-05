# Proposal: check-duplication

- Created: 2026-12-05
- Related: ADR-0003, ADR-0004

## Why

GitClear measured duplicated blocks rising sharply (+81%) and refactoring falling in
AI-assisted codebases: copying is cheaper for an agent than finding the existing helper.
Duplication then multiplies every future fix.

## What changes

- `check-duplication.sh` runs a pinned jscpd (5.4.3) over `[duplication] paths`, applies
  the shared excludes plus `[duplication] ignore`, and fails above `max_percentage`
  (default 3%), listing the largest clones as `file:start-end == file:start-end`.
- jscpd is found via `MAIKIT_JSCPD`, `node_modules/.bin/jscpd` or `PATH`; when it is
  missing the check fails with install instructions instead of silently passing.

## Out of scope

- Re-implementing clone detection. jscpd does that.

## Impact

New module `maikit.duplication`. Runtime dependency on jscpd (Node), pinned.
