# Capability: installer

Installing maikit into a target repository: detection, idempotency, safety.

## Requirements

### Requirement: Language detection

The installer SHALL detect Python, TypeScript/JavaScript, Java, .NET and Go from their
manifest files, fill `.maikit/config.toml` and AGENTS.md with matching commands, and copy only
the matching architecture-test examples. `--lang` SHALL override detection.

#### Scenario: Python project
- GIVEN a target with pyproject.toml
- WHEN install.sh runs
- THEN config and AGENTS.md contain the ruff and pytest commands and only
  .maikit/arch-tests/python/ is copied

### Requirement: Idempotent and non-destructive

A second run SHALL change nothing. An existing file with different content SHALL be kept and
the kit's version written next to it as `<file>.kit-new`, unless `--force` is given.

#### Scenario: second run
- GIVEN a target where install.sh already ran
- WHEN install.sh runs again
- THEN no file changes and every file is reported as unchanged

#### Scenario: team-modified AGENTS.md
- GIVEN the team changed AGENTS.md after installing
- WHEN install.sh runs again without --force
- THEN AGENTS.md is untouched and AGENTS.md.kit-new holds the template version

### Requirement: Dry run

`--dry-run` SHALL report every action and write nothing.

#### Scenario: dry run
- GIVEN an empty target
- WHEN install.sh --dry-run runs
- THEN the target is still empty and the output lists the files it would create

### Requirement: Tool selection

`--tools` SHALL select which agent integrations are installed: claude (CLAUDE.md, .claude/),
codex (AGENTS.md only), cursor (.cursor/rules/maikit.mdc), copilot (.github/copilot-instructions.md).

#### Scenario: no Claude
- GIVEN --tools codex,cursor
- WHEN install.sh runs
- THEN no CLAUDE.md or .claude/ exists and .cursor/rules/maikit.mdc does

### Requirement: Stay inside the target

The installer SHALL write nothing outside the target directory and SHALL refuse `/` and the
home directory as targets.

#### Scenario: sibling directories untouched
- GIVEN a target inside a parent directory with other content
- WHEN install.sh runs

### Requirement: Kit code is isolated from project linters

The installer SHALL write `.maikit/ruff.toml` so that a project's ruff settings do not apply to
kit files under `.maikit/`.

### Requirement: Upgrade kit-owned files only

`install.sh --upgrade` SHALL overwrite kit-owned files under `.maikit/` with the kit's
version, remove kit files the kit no longer contains, report the old and new version, and
SHALL NOT modify any other file or create `.kit-new` files.

#### Scenario: outdated installation
- GIVEN an installation with an outdated core.py, an obsolete script, a team-edited AGENTS.md and config.toml
- WHEN install.sh --upgrade runs
- THEN core.py matches the kit, the obsolete script is removed, and AGENTS.md and config.toml are unchanged

#### Scenario: repeated upgrade
- GIVEN an upgraded installation
- WHEN install.sh --upgrade runs again
- THEN nothing changes ("0 updated, 0 removed")

#### Scenario: no installation
- GIVEN a directory without .maikit/config.toml
- WHEN install.sh --upgrade runs
- THEN it exits 2 with a fix

## Changes
- installer
- quick path: .maikit/ruff.toml (found while installing into examples/)
- installer-upgrade
