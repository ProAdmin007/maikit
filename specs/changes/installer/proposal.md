# Proposal: installer

- Created: 2026-12-05
- Related: ADR-0002, ADR-0004, ADR-0005

## Why

Teams adopt a framework when installing it takes one command and cannot damage their
repository. The kit consists of templates (agent rules, specs, ADRs, hooks, pre-commit,
CI, PR template) that must be adapted to the project's languages.

## What changes

- `templates/`: AGENTS.md (short, with command placeholders), CLAUDE.md (`@AGENTS.md`),
  Cursor/Copilot pointers, constitution, ADR template and ADR "adopt maikit", spec change
  template, `.maikit/config.toml`, Claude Code settings and five slash commands,
  pre-commit config, CI workflow, PR template.
- `install.sh`: detects languages (Python, TypeScript/JavaScript, Java, .NET, Go), fills the
  commands for them, copies only relevant parts, supports `--dry-run`, `--force`,
  `--tools claude,codex,cursor,copilot` and `--lang`, is idempotent, writes a `.kit-new` file
  instead of overwriting, and never writes outside the target directory.

## Out of scope

- Upgrading/merging changed team files automatically (the `.kit-new` file is for humans).

## Impact

New top-level `install.sh` and `templates/`.
