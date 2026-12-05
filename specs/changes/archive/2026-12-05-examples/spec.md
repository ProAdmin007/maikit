# Spec delta: examples

Capability: examples

## ADDED Requirements

### Requirement: Examples pass their own gates

Each example SHALL pass check-agents-md, check-adr, check-error-masking, check-duplication and
`maikit run lint test arch`.

#### Scenario: clean example
- GIVEN examples/python-service or examples/typescript-app unchanged
- WHEN the checks and `maikit run lint test arch` run
- THEN all exit 0

### Requirement: Kit stays in sync

A dry-run re-install into an example SHALL create nothing and report conflicts only for the
team's deliberate customizations (AGENTS.md, .maikit/config.toml).

#### Scenario: dry run on an installed example
- GIVEN an example
- WHEN install.sh --dry-run runs against it
- THEN it reports 0 created and conflicts only for AGENTS.md and .maikit/config.toml

### Requirement: Violations are caught with a fix

Each deliberate violation SHALL fail the matching check with a fix instruction.

#### Scenario: architecture violation
- GIVEN domain code importing infrastructure
- WHEN `maikit run arch` runs
- THEN it exits 1 with the rule's fix instruction

#### Scenario: empty catch
- GIVEN a new file with an empty except/catch
- WHEN check-error-masking runs
- THEN it exits 1 naming the file with "Fix: Handle the error"

#### Scenario: duplicated code
- GIVEN a copied domain module
- WHEN check-duplication runs
- THEN it exits 1 naming the copy with "Fix: Extract the duplicated logic"

#### Scenario: oversized AGENTS.md
- GIVEN 60 extra lines of generic advice in AGENTS.md
- WHEN check-agents-md runs
- THEN it exits 1 with "Fix: Shorten it"

## MODIFIED Requirements

## REMOVED Requirements
