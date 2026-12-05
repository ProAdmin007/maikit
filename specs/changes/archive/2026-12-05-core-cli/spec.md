# Spec delta: core-cli

Capability: cli

## ADDED Requirements

### Requirement: Command dispatch

The `maikit` entry point SHALL dispatch sub-commands and explain unknown ones.

#### Scenario: unknown command
- GIVEN any project
- WHEN `maikit frobnicate` runs
- THEN it exits 2 and prints "Fix: run 'maikit help'"

### Requirement: Strict configuration

Unknown sections or keys and invalid TOML in `.maikit/config.toml` SHALL fail with a fix.

#### Scenario: misspelled section
- GIVEN a config with `[comands]`
- WHEN any command runs
- THEN it exits 2 naming the unknown section and listing valid ones

### Requirement: Spec changes

`maikit spec new <id>` SHALL create a change from the template; `maikit spec archive <id>`
SHALL refuse while tasks are open, scenarios or the capability are missing, or the current
spec does not name the change, and SHALL otherwise move it to `specs/changes/archive/<date>-<id>/`.

#### Scenario: open task blocks archiving
- GIVEN a change whose tasks.md has "- [ ] write the docs"
- WHEN `maikit spec archive` runs
- THEN it exits 1 listing the open task and how to resolve it

#### Scenario: finished change is archived
- GIVEN all tasks checked and specs/current/<capability>/spec.md naming the change
- WHEN `maikit spec archive` runs
- THEN the folder moves to specs/changes/archive/<date>-<id>/
