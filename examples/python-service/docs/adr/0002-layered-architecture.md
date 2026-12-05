# ADR-0002: Layered architecture with an independent domain

- Status: accepted
- Date: 2026-12-05

## Context

The service is changed by humans and AI agents. Without enforced boundaries, agents take the
shortest path and import infrastructure directly from domain code.

## Decision

We will use three layers, `inventory.api` > `inventory.service` > `inventory.domain`, with
`inventory.infrastructure` implementing domain Protocols. The domain does no I/O.

## Consequences

- Enforced by import-linter contracts in `.importlinter` (`commands.arch`).
- New adapters live in `inventory.infrastructure` and are wired in `inventory.api`.
