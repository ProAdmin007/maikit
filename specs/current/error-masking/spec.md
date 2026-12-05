# Capability: error-masking

Detection of empty catch/except blocks and other swallowed errors.

## Requirements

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

### Requirement: Baseline for existing findings

`--update-baseline` SHALL record every current finding with a count per fingerprint
(file, problem, normalized code line). Subsequent runs SHALL ignore up to that many matching
findings and fail on any others.

#### Scenario: legacy finding accepted
- GIVEN src/legacy.py with an empty except, recorded with --update-baseline
- WHEN check-error-masking runs
- THEN it exits 0 and reports "1 known finding(s)" ignored

#### Scenario: new finding blocked
- GIVEN a baseline and a new file with an empty except
- WHEN check-error-masking runs
- THEN it exits 1 naming only the new file

#### Scenario: code moved
- GIVEN a baselined finding whose line number changed
- WHEN check-error-masking runs
- THEN it still passes

### Requirement: Shrinking the baseline

When baselined findings no longer occur, the check SHALL pass and say how to remove them; an
unreadable baseline SHALL fail with instructions to regenerate it.

## Changes
- check-error-masking
- error-masking-baseline
