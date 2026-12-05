# AGENTS.md

Rules for AI coding agents in this repository. Limit: 80 lines (checked by
`.maikit/scripts/check-agents-md.sh`). Write only what an agent cannot learn from the code.

## Commands

These must match `.maikit/config.toml`: hooks and CI run the same commands (checked).

- Setup: `npm ci`
- Format: `npx --no-install prettier --write .`
- Lint: `npx --no-install tsc --noEmit`
- Test: `npm test`
- Architecture tests: `npx --no-install depcruise src --config .dependency-cruiser.cjs --output-type err-long`
- Architecture tests: `npx --no-install depcruise src --config .dependency-cruiser.cjs --output-type err-long`
- All checks before you finish: `pre-commit run --all-files`

## Forbidden patterns

- Empty `catch`/`except` blocks or swallowed errors: handle, log with context, or rethrow.
- Copy-pasted logic: reuse the existing helper, or extract one and call it from both places.
- New dependencies without a sentence in the PR explaining why.
- Weakening a test, lint rule or check to make it pass.

- `any` in `src/domain`: model the type explicitly (ADR-0002).

## Specs and decisions

- Principles: [specs/constitution.md](specs/constitution.md)
- Decisions: [docs/adr/](docs/adr/). Do not deviate from an accepted ADR. Propose a new one
  with `.maikit/scripts/maikit adr new "<title>"` (status `proposed`) and stop for review.
- Superseded ADRs: follow the `Superseded by:` link; never apply the old decision.
- Features: `.maikit/scripts/maikit spec new <id>`, then fill `specs/changes/<id>/` and get it
  reviewed before coding. Implement tasks in order; every scenario gets a test.
- Small bug fixes may skip the spec: write `Quick-path: <reason>` in the commit message.
- `feat`/`fix`/`refactor`/`perf` commits name a spec path, an ADR (`ADR-0007`) or a quick path.
