# Capability: cli

The `maikit` command and its shared core.

## Requirements

### Requirement: Command dispatch
The `maikit` entry point SHALL dispatch sub-commands and explain unknown ones with a fix.

### Requirement: Python discovery
Entry points SHALL find Python 3.11+ (`MAIKIT_PYTHON`, `python3`, `python`) and otherwise
fail with installation instructions.

### Requirement: Strict configuration
Unknown sections or keys and invalid TOML in `.maikit/config.toml` SHALL fail with a fix.

### Requirement: Spec changes
`maikit spec new <id>` creates a change from the template. `maikit spec archive <id>` refuses
while tasks are open, scenarios or the capability are missing, or the current spec does not
name the change; otherwise it moves the change to `specs/changes/archive/<date>-<id>/`.

## Changes
- core-cli
