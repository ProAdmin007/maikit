# Spec delta: optional-node-locally

Capability: duplication

## ADDED Requirements

### Requirement: Node.js optional locally, mandatory in CI

When jscpd cannot be found, check-duplication SHALL exit 0 with a SKIPPED warning, unless `CI` or
`MAIKIT_REQUIRE_JSCPD` is truthy, in which case it SHALL fail with installation instructions.

#### Scenario: developer without Node.js
- GIVEN no jscpd on PATH or in node_modules and CI unset
- WHEN check-duplication runs
- THEN it exits 0 and prints "SKIPPED locally" and "CI still enforces this check"

#### Scenario: CI without jscpd
- GIVEN no jscpd and CI=true
- WHEN check-duplication runs
- THEN it exits 1 naming jscpd@5.4.3

## MODIFIED Requirements

## REMOVED Requirements
