# Proposal: installer-upgrade

- Created: 2026-12-05
- Related: ADR-0002

## Why

Every project carries its own copy of the kit in `.maikit/`. Upgrading meant deleting
`.maikit/scripts/` and re-running the installer, then merging `.kit-new` files. With several
projects on the kit that becomes the reason not to upgrade.

## What changes

- `install.sh --upgrade` overwrites only kit-owned files: `.maikit/scripts/**`, the installed
  `.maikit/arch-tests/<language>/**`, `.maikit/ruff.toml` and `.maikit/VERSION`, and removes
  kit files that no longer exist in the new version.
- Team-owned files (AGENTS.md, CLAUDE.md, ADRs, specs, `.maikit/config.toml`, the error-masking
  baseline, CI and pre-commit config) are never touched; the output says how to preview
  template changes for them (`--dry-run`).
- Works with `--dry-run`. Refuses targets without an installation.

## Out of scope

- Fetching a new kit version (the user checks out the version they want).

## Impact

`install.sh`; ADR-0002's upgrade note is updated.
