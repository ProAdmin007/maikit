# Concepts: the five layers

maikit combines five layers. The first three give agents and humans the right context; the
last two make sure that what must happen does happen, and that humans keep understanding the
code. Each layer is small on purpose.

| Layer | Purpose | Files | Enforced by |
|---|---|---|---|
| 1. Rules for agents | Tell every agent what it cannot learn from the code | `AGENTS.md`, `CLAUDE.md`, pointer files | `check-agents-md` |
| 2. Specs | Make the intended behaviour the source of truth | `specs/constitution.md`, `specs/changes/`, `specs/current/` | `maikit spec archive`, `check-spec-links` |
| 3. Decisions | Record why the architecture is as it is | `docs/adr/NNNN-*.md` | `check-adr` |
| 4. Enforcement | Turn rules into deterministic checks | `.maikit/config.toml`, `.claude/settings.json`, `.pre-commit-config.yaml`, CI workflow, architecture tests | hooks, pre-commit, CI |
| 5. Humans and metrics | Keep humans as owners; measure outcomes | PR template, `/explain-change`, [metrics.md](metrics.md) | review, metrics |

## 1. Rules for agents

`AGENTS.md` is the cross-tool standard (Agentic AI Foundation), read by Codex, Cursor,
Copilot, Gemini CLI, Claude Code (via `CLAUDE.md`) and many others. Research on context
files (Gloaguen et al., ICLR 2026, "Evaluating AGENTS.md") found that they raise cost by
20% or more, that generic or generated content does not help or slightly hurts, and that
short, human-written, non-obvious instructions help slightly. So maikit's AGENTS.md
contains only exact commands, forbidden patterns, and where specs and ADRs live, and stays
under 80 lines. `check-agents-md` rejects overview sections, dead links and commands that
differ from the ones hooks and CI run. Monorepos can add a nested `AGENTS.md` per package.

## 2. Specs

The spec is the source of truth, code is derived from it (spec-driven development). maikit
follows OpenSpec's change model, which works for existing codebases: each change is a folder
`specs/changes/<id>/` with `proposal.md` (why), `spec.md` (requirements with GIVEN/WHEN/THEN
scenarios, each one a test) and `tasks.md` (small, independently testable steps). When a
change is done, its requirements are merged into `specs/current/<capability>/spec.md` and the
folder moves to `specs/changes/archive/`. A project-wide `constitution.md` (from GitHub Spec
Kit) holds the non-negotiable principles. Small bug fixes take the quick path: a
`Quick-path: <reason>` line instead of a spec, for diffs up to 100 lines.

## 3. Decisions

Architecture Decision Records are Markdown files in the repository, reviewed like code, with
an explicit status: `proposed`, `accepted`, `superseded` or `deprecated`. Agents propose an
ADR (`maikit adr new`, status `proposed`) instead of deviating from the architecture on their
own. A known failure mode is agents applying outdated ADRs; `check-adr` therefore requires
that a superseded ADR links to an accepted successor that links back, and that AGENTS.md,
the constitution and current specs never point to a superseded ADR.

## 4. Enforcement

Instruction files are requests; agents do not always follow them. Everything that must
happen is a deterministic check, and all checks read their commands from one file,
`.maikit/config.toml`, so instructions and checks cannot drift apart.

- **Claude Code hooks**: after every edit, format and lint that file (blocking with the tool
  output on failure); before stopping, run the fast tests (blocking once if they fail);
  before a Bash command (also inside `bash -c`, `eval` and `$(...)`), block destructive commands
  and ask the human before commands that
  discard local work.
- **pre-commit**: gitleaks, format and lint, `check-agents-md`, `check-adr`,
  `check-error-masking`, `check-duplication`, and `check-spec-links` on the commit message.
- **CI**: everything again plus lint, tests and architecture tests, so tools without hooks
  (Cursor, Copilot, Codex) are covered too.
- **Architecture tests (fitness functions)**: layer and boundary rules as tests that fail
  the build: import-linter (Python), dependency-cruiser (TypeScript/JavaScript), ArchUnit
  (Java), NetArchTest (.NET), arch-go (Go). Examples are in `.maikit/arch-tests/`.

Every failing check prints what is wrong, where, and a `Fix:` line: error messages are
prompts, so an agent or a human can continue without searching.

## 5. Humans and metrics

GitClear measured duplicated code rising sharply and refactoring falling in AI-assisted
codebases; DORA 2025 found that AI amplifies a team's existing strengths and weaknesses.
maikit therefore limits duplicated blocks, rejects swallowed errors, and recommends outcome
metrics (rework rate, change failure rate) instead of lines of code; see
[metrics.md](metrics.md). The pull request template asks the author to explain the change
in their own words, link the spec or ADR, and justify new dependencies; `/explain-change`
prepares a briefing that helps reviewers build understanding instead of ticking boxes.
