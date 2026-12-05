# Capability: spec-links

Traceability: commits and pull requests link to a spec or ADR, or take the quick path.

## Requirements

### Requirement: Link required

A commit message or PR description of a non-exempt type SHALL contain at least one existing
spec path, ADR path or ADR number, or a valid quick path.

#### Scenario: feature without link
- GIVEN the commit message "feat: export orders"
- WHEN check-spec-links runs in the commit-msg stage
- THEN it exits 1 with "does not link to a spec or ADR" and example lines to add

#### Scenario: archived change still resolves
- GIVEN specs/changes/archive/2026-11-01-old-change exists
- WHEN a message references specs/changes/old-change
- THEN the check passes

### Requirement: No dead links

Every referenced spec path or ADR number SHALL exist.

#### Scenario: unknown ADR
- GIVEN no ADR-0042
- WHEN a message mentions ADR-0042
- THEN the check fails naming 'ADR-0042'

### Requirement: Quick path for small fixes

`Quick-path: <reason>` SHALL be accepted only with a reason of at least 10 characters and a
diff of at most `spec_links.quick_path_max_lines` changed lines.

#### Scenario: quick path too large
- GIVEN quick_path_max_lines = 5 and 20 staged lines
- WHEN the message uses Quick-path
- THEN it fails with "changes 20 lines (limit 5)" and suggests `maikit spec new`

### Requirement: CI inputs

`--commits RANGE` SHALL check every non-merge commit and name offending ones; `--pr-event`
SHALL check the PR title and body with HTML comments removed and skip non-PR events.

#### Scenario: template hint is not a link
- GIVEN a PR body whose only spec link is inside an HTML comment
- WHEN check-spec-links --pr-event runs

## Changes
- check-spec-links
