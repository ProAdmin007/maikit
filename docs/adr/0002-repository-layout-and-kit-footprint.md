# ADR-0002: Repository layout and the kit's footprint in target repositories

- Status: accepted
- Date: 2026-12-05

## Context

The kit is copied into existing repositories that already have their own `scripts/`,
`docs/` and tooling. Anything we add must be easy to find, easy to remove and must
not collide with what a team already has.

## Decision

- In this repository: `scripts/` holds the check implementation, `templates/` holds
  every file the installer may copy, `arch-tests/` holds runnable fitness-function
  examples per language, `examples/` holds two projects with the kit installed.
- In a target repository, kit-owned machinery lives under one folder, `.maikit/`
  (scripts, config, arch-test examples). Only files that tools look for in fixed
  places go elsewhere: `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.pre-commit-config.yaml`,
  `.github/`, `specs/` and `docs/adr/`.

## Consequences

- Removing the kit is: delete `.maikit/` and the few well-known files.
- The installer never overwrites a file without `--force`; it writes `<file>.kit-new`
  instead. Upgrading the kit uses `install.sh --upgrade`, which overwrites only kit-owned
  files in `.maikit/` (scripts, arch-test examples, ruff.toml) and never team-owned ones.
