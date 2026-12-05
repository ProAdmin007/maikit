# Metrics: which signals to watch, and which thresholds

AI makes it cheap to produce code, so volume says nothing. GitClear's analysis of
AI-assisted repositories found duplicated blocks rising sharply (+81%) and refactoring
("moved" code) falling; DORA 2025 found that AI amplifies what a team already does well or
badly. Measure the health of the codebase and the outcomes of changes, not output.

## Enforced by maikit

| Signal | Default threshold | Where | How to tune |
|---|---|---|---|
| Duplicated lines (code formats only) | at most 3% | `check-duplication` (jscpd) | `[duplication] max_percentage`; start at your baseline, lower it over time |
| Swallowed errors (empty catch/except, discarded promise errors, `_ = err`) | 0 unjustified | `check-error-masking` | justify with `maikit: allow-error-masking <reason>` on the line |
| AGENTS.md size | 80 lines root and nested | `check-agents-md` | `[agents_md] max_lines`, `nested_max_lines` |
| Stale decisions | 0 references to superseded ADRs | `check-adr` | update the reference to the successor |
| Untraceable changes | every `feat`/`fix`/`refactor`/`perf` commit and PR links a spec/ADR | `check-spec-links` | quick path for diffs up to `quick_path_max_lines` (100) |
| Boundary violations | 0 | architecture tests (`commands.arch`) | change the rule only through an ADR |

## Watch, do not gate

These are trends to review monthly or per release. Gating on them invites gaming.

| Signal | Why | How to measure |
|---|---|---|
| Rework rate | DORA's fifth key metric: share of deployments that are unplanned fixes for user-facing problems | label fix deployments in your release tooling; `fix` commits per release as a proxy: `git log --oneline v1.4..v1.5 \| grep -c '^[0-9a-f]* fix'` |
| Change failure rate | share of changes that cause a failure in production | incidents or rollbacks per deployment (DORA, Four Keys) |
| Churn of new code | code rewritten within about three weeks of being written signals misunderstood changes (GitClear) | GitClear, or compare `git log --numstat --since=3.weeks` with `git blame` age |
| Quick-path share | a rising share means specs are being skipped | `git log --since=30.days --format=%B \| grep -c '^Quick-path:'` against the number of `feat`/`fix` commits |
| Justified error masking | each marker is an accepted risk; the count should stay small | `git grep -c 'maikit: allow-error-masking'` |
| Proposed ADRs older than 30 days | undecided architecture blocks agents and people | `grep -l 'Status: proposed' docs/adr/*.md` with the file dates |
| Review depth | understanding, not rubber-stamping | time to first review, comments per PR, PRs merged without comments |

## Do not use

- **Lines of code, number of PRs, share of AI-generated code**: they reward volume, which
  AI makes free, and say nothing about maintainability.
- **Raw coverage percentage as a gate**: agents can write assertion-free tests. Prefer
  "every spec scenario has a test", which review can verify against `spec.md`.

## Setting thresholds in an existing codebase

1. Run `check-duplication` once and set `max_percentage` just above the current value.
2. Lower it by about 0.5 percentage points per quarter as refactoring removes clones.
3. For error masking, record a baseline (`check-error-masking.sh --update-baseline`): existing
   findings are accepted, new ones fail. Track the size of the baseline file as a trend and
   shrink it by fixing old findings.
