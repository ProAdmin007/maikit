# Proposal: check-agents-md

- Created: 2026-12-05
- Related: ADR-0004, ADR-0005

## Why

AGENTS.md files grow into generic repository overviews that cost tokens and do not
help (Gloaguen et al., ICLR 2026), and their commands drift away from what hooks and
CI actually run. Both problems are invisible until an agent does the wrong thing.

## What changes

- `check-agents-md.sh` enforces length, required sections, no overview-type sections,
  no dead links, command sync with `.maikit/config.toml`, and that CLAUDE.md and
  Copilot instructions point to AGENTS.md.

## Out of scope

- Judging the quality of the prose.

## Impact

New module `maikit.agents_md`; no new dependencies.
