# Spec delta: error-masking-baseline

Capability: error-masking

## ADDED Requirements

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

## MODIFIED Requirements

## REMOVED Requirements
