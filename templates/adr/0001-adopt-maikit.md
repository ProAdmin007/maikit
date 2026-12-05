# ADR-{{ADR_NUMBER}}: Adopt maikit for AI-assisted development

- Status: proposed
- Date: {{DATE}}

## Context

We build software with AI coding agents. Code now grows faster than we understand it:
duplication rises, refactoring falls and agents cross architecture boundaries without
noticing. Instruction files alone are not followed reliably.

## Decision

We adopt maikit:

- `AGENTS.md` (short, checked) is the single instruction file; `CLAUDE.md` imports it.
- Specs in `specs/` (constitution, changes, current) and ADRs in `docs/adr/` are the
  source of truth; commits and pull requests link to them or use the quick path.
- Rules that must hold are enforced by Claude Code hooks, pre-commit and CI, using the
  commands in `.maikit/config.toml`.

## Consequences

- Every `feat`/`fix`/`refactor` commit links to a spec or ADR, or states a quick path.
- Empty catch blocks, duplication above the threshold, stale ADR references and an
  oversized AGENTS.md fail the build, with instructions on how to fix them.
- Accepting this ADR (status `accepted`) is part of the pull request that installs maikit.
