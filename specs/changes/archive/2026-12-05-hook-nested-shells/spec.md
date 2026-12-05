# Spec delta: hook-nested-shells

Capability: enforcement

## ADDED Requirements

### Requirement: Wrapped commands are inspected

The PreToolUse hook SHALL apply its block and ask rules to commands inside `<shell> -c "..."`,
`eval "..."`, `$(...)` and backticks, nested up to four levels.

#### Scenario: force push wrapped in bash -c
- GIVEN the agent runs `bash -c "git push --force origin main"`
- WHEN the pre-bash hook runs
- THEN it exits 2 with "maikit blocked this command"

#### Scenario: harmless wrapped command
- GIVEN the agent runs `bash -c "git status"`
- WHEN the pre-bash hook runs
- THEN it passes silently

## MODIFIED Requirements

## REMOVED Requirements
