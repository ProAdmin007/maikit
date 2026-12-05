# Spec delta: check-error-masking

Capability: error-masking

## ADDED Requirements

### Requirement: Detect swallowed errors

The check SHALL report empty exception handlers and error-discarding promise handlers in the
supported languages with file, line, a snippet and a fix that names the allow marker.

#### Scenario: empty Python except
- GIVEN `except ValueError: pass` in src/app.py
- WHEN check-error-masking runs
- THEN it exits 1 with "src/app.py:3" and "Fix: Handle the error"

#### Scenario: empty TypeScript catch with only a comment
- GIVEN `catch (err: unknown) { // ignore }`
- WHEN check-error-masking runs
- THEN it fails

#### Scenario: handled error
- GIVEN a catch block that logs and rethrows
- WHEN check-error-masking runs
- THEN it passes

### Requirement: Justified exceptions only

A `maikit: allow-error-masking <reason>` marker on the handler line, the line above, or inside
the block SHALL suppress the report; a marker without reason SHALL itself be reported.

#### Scenario: marker without reason
- GIVEN `except ImportError:  # maikit: allow-error-masking`
- WHEN check-error-masking runs
- THEN it fails with "without a reason"

### Requirement: Scope

Without arguments the check SHALL scan `[error_masking] paths` minus excludes; with file
arguments (pre-commit) it SHALL scan only those files, still honouring excludes. Python files
with syntax errors SHALL be skipped and named, not fail the check.
