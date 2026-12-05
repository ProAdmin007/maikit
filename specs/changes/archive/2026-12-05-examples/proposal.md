# Proposal: examples

- Created: 2026-12-05
- Related: ADR-0001

## Why

A framework is only credible when it demonstrably works in real projects, including the
moment a team adopts it. Two small but realistic projects with the kit installed show the
result and prove, in tests, that every check catches what it promises to catch.

## What changes

- `examples/python-service`: inventory service (src layout, ruff, pytest, import-linter).
- `examples/typescript-app`: cart app (Node 24 type stripping, tsc, prettier, node:test,
  dependency-cruiser, jscpd).
- Both installed with `install.sh` and then adapted like a team would: architecture tests
  configured, adopt-ADR accepted, an architecture ADR, a current spec, one project rule.
- `tests/test_examples.py`: checks pass; a re-install dry run finds the kit up to date;
  an architecture violation, an empty catch, duplicated code and an oversized AGENTS.md
  are each caught with a fix instruction.

## Out of scope

- Real deployments, frameworks or databases.

## Impact

Dogfooding found and fixed three kit problems: project linters failing on `.maikit/`,
documentation diluting the duplication percentage, and archived change ids matched by suffix.
