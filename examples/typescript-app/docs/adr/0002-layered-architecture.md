# ADR-0002: Layered architecture with an independent domain

- Status: accepted
- Date: 2026-12-05

## Context

The app is changed by humans and AI agents. Without enforced boundaries, agents take the
shortest path and import infrastructure directly from domain code.

## Decision

We will keep business rules in `src/domain` (no I/O, no imports from `src/infrastructure` or
`src/api`). `src/infrastructure` implements domain interfaces; `src/api` wires them together.

## Consequences

- Enforced by dependency-cruiser rules in `.dependency-cruiser.cjs` (`commands.arch`).
