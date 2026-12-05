# ADR-0006: Lightweight, change-based specs with a constitution and a quick path

- Status: accepted
- Date: 2026-12-05

## Context

Spec-driven development makes the spec the source of truth and code a derivative.
OpenSpec's change model works for existing codebases; GitHub Spec Kit adds a
project-wide constitution. Heavy multi-role ceremony (BMAD-style) is ignored by
teams under time pressure, and small bug fixes do not need a specification.

## Decision

- `specs/constitution.md`: non-negotiable project principles.
- `specs/changes/<id>/` with `proposal.md` (why), `spec.md` (requirements with
  GIVEN/WHEN/THEN scenarios that map one-to-one to tests) and `tasks.md` (each task
  independently testable).
- `maikit spec archive <id>` refuses to archive until every task is checked and the
  capability's current spec in `specs/current/<capability>/spec.md` names the change;
  it then moves the folder to `specs/changes/archive/<date>-<id>/`.
- Quick path: a commit or PR stating `Quick-path: <reason>` needs no spec, as long as
  the diff stays under `spec_links.quick_path_max_lines` (default 100).

## Consequences

- Every non-trivial change is traceable to a document a human can read.
- `check-spec-links` enforces the link, so the rule does not depend on agent memory.
