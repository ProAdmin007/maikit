# Spec delta: installer-upgrade

Capability: installer

## ADDED Requirements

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

## MODIFIED Requirements

## REMOVED Requirements
