# AGENTS.md

Rules for AI coding agents in this repository. Limit: 80 lines (checked by
`.maikit/scripts/check-agents-md.sh`). Write only what an agent cannot learn from the code.

## Commands

These must match `.maikit/config.toml`: hooks and CI run the same commands (checked).

- Setup: `python -m pip install -e . import-linter==2.17 ruff==0.17.6 pytest==9.2.0`
- Format: `ruff format .`
- Lint: `ruff check .`
- Test: `python -m pytest -q`
- Architecture tests: `lint-imports`
- Architecture tests: `PYTHONPATH=src lint-imports`
- All checks before you finish: `pre-commit run --all-files`

## Forbidden patterns

- Empty `catch`/`except` blocks or swallowed errors: handle, log with context, or rethrow.
- Copy-pasted logic: reuse the existing helper, or extract one and call it from both places.
- New dependencies without a sentence in the PR explaining why.
- Weakening a test, lint rule or check to make it pass.

- I/O (files, network, clock) inside `inventory.domain`: keep it in infrastructure (ADR-0002).

## Specs and decisions

- Principles: [specs/constitution.md](specs/constitution.md)
- Decisions: [docs/adr/](docs/adr/). Do not deviate from an accepted ADR. Propose a new one
  with `.maikit/scripts/maikit adr new "<title>"` (status `proposed`) and stop for review.
- Superseded ADRs: follow the `Superseded by:` link; never apply the old decision.
- Features: `.maikit/scripts/maikit spec new <id>`, then fill `specs/changes/<id>/` and get it
  reviewed before coding. Implement tasks in order; every scenario gets a test.
- Small bug fixes may skip the spec: write `Quick-path: <reason>` in the commit message.
- `feat`/`fix`/`refactor`/`perf` commits name a spec path, an ADR (`ADR-0007`) or a quick path.
