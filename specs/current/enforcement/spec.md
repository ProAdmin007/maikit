# Capability: enforcement

Deterministic enforcement: named commands, on-edit checks and Claude Code hooks.

## Requirements

### Requirement: Named commands

`maikit run <name>...` SHALL execute the configured commands, skip empty ones with a notice,
and fail with the command, its exit code and a fix when one fails.

#### Scenario: failing lint
- GIVEN commands.lint exits 3
- WHEN `maikit run lint` runs
- THEN it exits 1 and names the command and exit code

### Requirement: Destructive Bash commands

The PreToolUse hook SHALL block (exit 2, with a fix) destructive commands and SHALL return a
permission decision "ask" for commands that discard local work.

#### Scenario: force push to main
- GIVEN the agent runs `git push --force origin main`
- WHEN the pre-bash hook runs
- THEN it exits 2 with "maikit blocked this command" and a Fix line

#### Scenario: hard reset
- GIVEN the agent runs `git reset --hard HEAD~1`
- WHEN the pre-bash hook runs
- THEN it prints a JSON permission decision "ask"

#### Scenario: quoted text is not a command
- GIVEN the agent runs `echo 'rm -rf /'`
- WHEN the pre-bash hook runs
- THEN it passes silently

### Requirement: Format and lint on edit

The PostToolUse hook SHALL run the matching `[[on_edit]]` commands for the edited file and
block with their output when one fails; missing tools and files outside the project SHALL NOT block.

#### Scenario: lint error after edit
- GIVEN an on_edit command that fails with "E501 line too long"
- WHEN the post-edit hook runs for that file
- THEN it exits 2 showing the output and "Fix: resolve the problems above"

### Requirement: Tests before stopping

The Stop hook SHALL run `commands.test_fast` (or `test`) when the working tree has changes and
block once with the failing output; it SHALL pass when `stop_hook_active` is true.

#### Scenario: failing tests at stop
- GIVEN test_fast fails and the tree has changes
- WHEN the stop hook runs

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

## Changes
- enforcement-hooks
- hook-nested-shells
