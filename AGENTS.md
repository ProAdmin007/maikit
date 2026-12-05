# AGENTS.md

Rules for agents working on maikit itself. Hard limit: 80 lines (checked).
Principles: [specs/constitution.md](specs/constitution.md).

## Commands

Run from the repository root with the virtualenv active.

- Setup: `python -m pip install -r requirements-dev.txt && npm ci`
- Format: `ruff format scripts/lib tests`
- Lint: `ruff check scripts/lib tests && shellcheck -x install.sh scripts/maikit scripts/*.sh`
- Test: `python -m pytest -q`
- Architecture: `PYTHONPATH=scripts/lib lint-imports`
- All checks on this repo: `pre-commit run --all-files`

## Forbidden patterns

- Third-party imports in `scripts/lib/maikit/` (standard library only, ADR-0003).
- `maikit.core` importing any check module; check modules importing each other
  (enforced by `lint-imports`, contract in `.importlinter`).
- Bash without `set -euo pipefail`; `curl`/`wget` in hooks or installer.
- Error messages without a `Fix:` line. Every failure must say how to fix it.
- Empty `except`/`catch` blocks outside test fixtures.
- Writing anything outside the target directory in `install.sh`.
- Generated, generic text in `templates/AGENTS.md.tmpl`: keep it short and specific.

## Specs and decisions

- Decisions: [docs/adr/](docs/adr/). Do not deviate from an accepted ADR; propose a
  new one instead: `scripts/maikit adr new "<title>"` (status `proposed`).
- Never apply a superseded ADR; follow its `Superseded by:` link.
- Larger work: `scripts/maikit spec new <id>`, fill `specs/changes/<id>/`, implement
  task by task, update `specs/current/<capability>/spec.md`, then
  `scripts/maikit spec archive <id>`.
- Commits: Conventional Commits. `feat`/`fix`/`refactor`/`perf` commits name a spec
  path, an `ADR-NNNN`, or `Quick-path: <reason>` for small fixes.

## Testing rules

- Every check gets tests for passing input and for each failure mode, asserting the
  `Fix:` text. Tests drive the bash entry points, not the Python internals.
- Tests that need jscpd, lint-imports or dependency-cruiser skip when the tool is
  missing; CI installs them all, so they never skip there.
