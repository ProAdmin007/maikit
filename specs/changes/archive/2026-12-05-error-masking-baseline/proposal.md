# Proposal: error-masking-baseline

- Created: 2026-12-05
- Related: ADR-0006

## Why

In an existing codebase `check-error-masking` can report hundreds of findings on day one. The
only option so far was excluding whole folders, which also hides new problems there. Tools such
as ruff and detekt solve this with a baseline: accept what exists, block what is new.

## What changes

- `check-error-masking.sh --update-baseline` writes all current findings to
  `[error_masking] baseline` (default `.maikit/error-masking-baseline.json`).
- Later runs ignore findings in the baseline and fail only on new ones.
- Fingerprints are file + problem + normalized code line, not line numbers, so moving code
  does not invalidate the baseline; counts make a second identical swallow a new finding.
- Fixed findings are reported (not failed) so the baseline can be shrunk.

## Out of scope

- Baselines for the other checks (duplication already has a threshold).

## Impact

`maikit.error_masking`, config default, config template.
