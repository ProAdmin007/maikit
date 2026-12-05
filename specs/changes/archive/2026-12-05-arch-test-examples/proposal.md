# Proposal: arch-test-examples

- Created: 2026-12-05
- Related: ADR-0002

## Why

Agents cross architecture boundaries without noticing ("just import the repository from
the domain"). Boundaries written in prose are ignored; boundaries written as tests fail the
build. Teams need a working starting point in their own language.

## What changes

- `arch-tests/<language>/`: a tiny runnable sample (domain, infrastructure, api) plus
  fitness functions with fix instructions in every failure message:
  - Python: import-linter 2.17 (layers + forbidden contract)
  - TypeScript/JavaScript: dependency-cruiser 18.9.0 (`--output-type err-long` prints fixes)
  - Java: ArchUnit 1.5.1 (`because(...)`)
  - .NET: NetArchTest 1.3.2 (assert message with offending types)
  - Go: arch-go v2.1.2
- The installer copies only the detected languages to `.maikit/arch-tests/`.

## Out of scope

- Generating rules from existing code.

## Impact

Framework CI runs every example and verifies that an injected violation fails.
