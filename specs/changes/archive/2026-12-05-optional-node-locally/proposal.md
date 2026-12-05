# Proposal: optional-node-locally

- Created: 2026-12-05
- Related: ADR-0003

## Why

jscpd needs Node.js, so Python-only teams without Node saw `check-duplication` fail on every
local run. That pushes people to disable the check instead of installing Node.

## What changes

- When jscpd is not found, the check prints a SKIPPED warning and exits 0 locally.
- It still fails when `CI` or `MAIKIT_REQUIRE_JSCPD` is `1`/`true`/`yes`, so CI keeps enforcing it.
- A jscpd that is found but fails (or an explicit `MAIKIT_JSCPD` that does not run) still fails.

## Out of scope

- A non-Node duplication detector.

## Impact

`maikit.duplication` only. pre-commit installs jscpd in its own Node environment as before.
