# ADR-0005: AGENTS.md is the canonical instruction file; other tools point to it

- Status: accepted
- Date: 2026-12-05

## Context

AGENTS.md is the cross-tool standard (Agentic AI Foundation, read by 30+ agents).
Claude Code reads `CLAUDE.md`, Cursor reads `.cursor/rules/`, Copilot reads
`.github/copilot-instructions.md`. Copies drift. Gloaguen et al. (ICLR 2026) found
that context files raise cost by 20%+ and that generic, generated content does not
help, while short human-written, non-obvious instructions help slightly.

## Decision

- Rules live only in `AGENTS.md` (root) and optional nested `AGENTS.md` per package.
- `CLAUDE.md` contains `@AGENTS.md` (an import, not a symlink: symlinks break on
  Windows checkouts). Cursor and Copilot get one-paragraph pointer files.
- The root AGENTS.md is limited to 80 lines and must contain the sections
  `Commands`, `Forbidden patterns` and `Specs and decisions`. Sections that restate
  what the code already shows (overview, project structure, tech stack) are rejected.
  `check-agents-md` enforces all of this.

## Consequences

- Teams write less, and what they write is about commands, prohibitions and pointers.
- Nested AGENTS.md files are checked for length and dead links only.
