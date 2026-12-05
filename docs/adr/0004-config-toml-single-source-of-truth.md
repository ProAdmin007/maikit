# ADR-0004: `.maikit/config.toml` is the single source of truth for commands and thresholds

- Status: accepted
- Date: 2026-12-05

## Context

Instruction files and checks drift apart: AGENTS.md says "run `npm test`" while CI
runs something else, and agents follow whichever they read last. Research on
AGENTS.md shows instructions are requests; only deterministic checks are guarantees.

## Decision

`.maikit/config.toml` declares the project's commands (`setup`, `format`, `lint`,
`test`, `test_fast`, `arch`), the per-file `on_edit` commands, and all thresholds.
Claude Code hooks, pre-commit and CI all execute commands from this file via
`.maikit/scripts/maikit run <name>`. `check-agents-md` fails when a configured
command does not appear verbatim in the root `AGENTS.md`.

## Consequences

- Changing a command is a one-line config change plus the matching AGENTS.md line;
  the check tells you if you forget the second half.
- Empty commands are skipped with a notice, so a team can adopt the kit before it
  has, for example, architecture tests.
