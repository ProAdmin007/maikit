# Capability: duplication

Duplicated-code threshold, measured with a pinned jscpd.

## Requirements

### Requirement: Duplication threshold

The check SHALL fail when jscpd reports a duplicated-lines percentage above
`[duplication] max_percentage`, listing up to ten largest clones with locations and a fix.

#### Scenario: copied function
- GIVEN the same 12-line function in src/a.js and src/b.js
- WHEN check-duplication runs with the default threshold
- THEN it exits 1 naming both files and "Fix: Extract the duplicated logic"

#### Scenario: below threshold
- GIVEN no significant duplication
- WHEN check-duplication runs
- THEN it exits 0 and prints the percentage and limit

### Requirement: Configurable scope

`paths`, `ignore`, `formats`, `min_tokens`, `min_lines` and `max_percentage` SHALL be configurable.
`formats` defaults to programming languages only: duplicated documentation or data files
SHALL NOT dilute or inflate the percentage.

#### Scenario: generated code ignored
- GIVEN the copy lives in generated/ and `ignore = ["generated/**"]`
- WHEN check-duplication runs
- THEN it passes

### Requirement: Never silently skip in CI

When jscpd fails, or is missing in CI, the check SHALL fail with installation instructions naming

### Requirement: Node.js optional locally, mandatory in CI

When jscpd cannot be found, check-duplication SHALL exit 0 with a SKIPPED warning, unless `CI` or
`MAIKIT_REQUIRE_JSCPD` is truthy, in which case it SHALL fail with installation instructions.

#### Scenario: developer without Node.js
- GIVEN no jscpd on PATH or in node_modules and CI unset
- WHEN check-duplication runs
- THEN it exits 0 and prints "SKIPPED locally" and "CI still enforces this check"

#### Scenario: CI without jscpd
- GIVEN no jscpd and CI=true
- WHEN check-duplication runs
- THEN it exits 1 naming jscpd@5.4.3

## Changes
- check-duplication
- quick path: measure code formats only (found while installing into examples/)
- optional-node-locally
