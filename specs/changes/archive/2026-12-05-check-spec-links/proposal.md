# Proposal: check-spec-links

- Created: 2026-12-05
- Related: ADR-0006

## Why

"Every change is traceable to a spec or decision" only holds if something checks it.
Agents happily produce large commits with no rationale; reviewers then have nothing
to compare the code against.

## What changes

- `check-spec-links.sh` for three inputs: a commit message file (pre-commit commit-msg
  stage), a commit range (CI), and a GitHub pull-request event (CI).
- Valid links: existing `specs/changes|current/...` paths (archived changes resolve),
  `docs/adr/NNNN-*.md` paths and `ADR-NNNN` numbers.
- Quick path: `Quick-path: <reason>` for diffs up to `spec_links.quick_path_max_lines`.
- Exempt commit types (docs, chore, ci, style, test, build by default), merges, reverts.

## Out of scope

- Judging whether the linked spec actually matches the code (that is what review is for).

## Impact

New module `maikit.spec_links`.
