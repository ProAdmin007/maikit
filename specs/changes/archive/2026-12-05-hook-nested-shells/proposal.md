# Proposal: hook-nested-shells

- Created: 2026-12-05
- Related: ADR-0004

## Why

Review found that `bash -c "git push --force origin main"` passed the PreToolUse hook: only
the outer command (`bash`) was inspected. Wrapping is exactly what an agent does when it
chains commands, so the guardrail must look inside.

## What changes

- The Bash hook also inspects the command string of `bash|sh|zsh|dash|ksh|ash|fish -c`,
  `eval "..."`, `$(...)` and backticks, recursively up to four levels.
- README states that server-side branch protection remains the real protection.

## Out of scope

- Scripts executed from files (`bash deploy.sh`): their content is not parsed.

## Impact

`maikit.hooks` only.
