# ADR-0001: Use maikit's own rules to build maikit

- Status: accepted
- Date: 2026-12-05

## Context

maikit asks teams to put agent instructions, specs, architecture decisions and
deterministic checks in their repositories. A framework that does not follow its
own rules is not credible, and dogfooding is the cheapest way to find friction.

## Decision

We will develop maikit with maikit: a short `AGENTS.md`, a constitution in
`specs/constitution.md`, ADRs in `docs/adr/`, one change folder in `specs/changes/`
per larger component (archived when done), and the same checks in pre-commit and CI
that the kit installs in other repositories.

## Consequences

- Every component lands as a change: proposal, spec with testable scenarios, tasks.
- The framework's own CI runs `check-agents-md`, `check-adr`, `check-error-masking`,
  `check-duplication` and `check-spec-links` against this repository.
- Friction we feel ourselves is fixed in the kit, not worked around locally.
