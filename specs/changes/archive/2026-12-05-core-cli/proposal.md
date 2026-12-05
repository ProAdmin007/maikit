# Proposal: core-cli

- Created: 2026-12-05
- Related: ADR-0003, ADR-0004, ADR-0006

## Why

Every check, hook and helper needs the same plumbing: find the project root, read
`.maikit/config.toml`, list files, run commands and report problems with a fix.
Without one shared core each check would re-implement it differently.

## What changes

- `scripts/maikit` entry point that finds Python 3.11+ and dispatches commands.
- `maikit.core`: config loading with strict validation, file discovery, reporting.
- `maikit spec new|archive` so the spec workflow is deterministic, not a convention.

## Out of scope

- The individual checks (separate changes).

## Impact

New Python package under `scripts/lib/maikit/`; standard library only.
