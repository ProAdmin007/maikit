# ADR-0003: Implement checks in standard-library Python behind bash entry points; test with pytest

- Status: accepted
- Date: 2026-12-05

## Context

The checks parse Markdown (ADR status lines, links), TOML configuration and source
code (empty `except`/`catch` blocks spanning several lines). Doing that in bash with
grep/sed is fragile and behaves differently across GNU, BSD and Git-for-Windows tools.
pre-commit, which the kit relies on, already requires Python.

## Decision

- Check logic is one Python package, `scripts/lib/maikit/`, using only the standard
  library, Python 3.11 or newer (for `tomllib`). No third-party runtime dependencies.
- Every user-facing entry point is a small bash script (`check-*.sh`, `maikit`) with
  `set -euo pipefail` that locates a suitable Python and delegates to the package.
- `install.sh` stays pure bash so installation needs nothing but a shell.
- Tests use pytest and drive the bash entry points as subprocesses, so they test what
  users run. bats is not used: it is not available on Windows by default and pytest
  fixtures make failure cases cheap to write.

## Consequences

- Target repositories need Python 3.11+ (checked with a clear error message).
- Python source can be checked with `ast` (exact) instead of regexes where possible.
