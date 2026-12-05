# Proposal: check-error-masking

- Created: 2026-12-05
- Related: ADR-0003

## Why

AI-generated code often "makes the error go away": empty catch blocks, `except: pass`,
`.catch(() => {})`. The code looks finished and passes tests, and the failure surfaces
much later, far from its cause. Reviewers miss it because the diff looks tidy.

## What changes

- `check-error-masking.sh` reports swallowed errors with file, line, snippet and fix:
  - Python (exact, via `ast`): empty `except` bodies (`pass`, `...`, string only) and
    `contextlib.suppress(Exception|BaseException)`.
  - JS/TS, Java, C#, Kotlin, Scala, PHP, Swift, Dart: empty `catch` blocks (comments
    count as empty) and promise `.catch()` handlers that discard the error.
  - Go: empty `if err != nil {}` and `_ = err`.
- Escape hatch: `maikit: allow-error-masking <reason>` on or just above the line; the
  reason is mandatory.

## Out of scope

- Data-flow analysis (e.g. an error logged at debug level and then dropped).

## Impact

New module `maikit.error_masking`.
