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

`paths`, `ignore`, `min_tokens`, `min_lines` and `max_percentage` SHALL be configurable.

#### Scenario: generated code ignored
- GIVEN the copy lives in generated/ and `ignore = ["generated/**"]`
- WHEN check-duplication runs
- THEN it passes

### Requirement: Never silently skip

When jscpd is missing or fails, the check SHALL fail with installation instructions naming

## Changes
- check-duplication
