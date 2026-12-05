# Proposal: enforcement-hooks

- Created: 2026-12-05
- Related: ADR-0004

## Why

Instructions are requests. To make "format and lint every edit", "tests pass before you
say you are done" and "never force-push main" guarantees, they have to run as code at the
moment the agent acts, with error messages the agent can act on.

## What changes

- `maikit run <name>`: run `[commands]` entries (used by CI and humans).
- `maikit on-edit <files>`: run the matching `[[on_edit]]` commands (used by pre-commit).
- `maikit hook pre-bash`: block `rm -r` on root/home/cwd, force pushes or deletion of
  protected branches, `--mirror`; ask the human before `git reset --hard`, `git clean -f`,
  `git checkout/restore .`, `git branch -D`, `git stash drop/clear`, `curl | sh`.
- `maikit hook post-edit`: run `[[on_edit]]` for the edited file, block (exit 2) with the
  tool output when it fails; skip with a notice when a tool is not installed.
- `maikit hook stop`: run `commands.test_fast` when the tree has changes, block once (exit 2)
  when tests fail; respects `stop_hook_active` to avoid loops.
- `templates/.claude/settings.json` wires the three hooks.

## Out of scope

- A sandbox. The Bash hook is a guardrail against accidents, not a security boundary.

## Impact

New modules `maikit.commands` and `maikit.hooks`; `[hooks]` config section.
