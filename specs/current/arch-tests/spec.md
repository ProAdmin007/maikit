# Capability: arch-tests

Architecture rules as executable tests (fitness functions) per language.

## Requirements

### Requirement: Runnable examples

Each language example SHALL pass on its sample code with pinned tool versions.

#### Scenario: clean sample
- GIVEN arch-tests/python unchanged
- WHEN `PYTHONPATH=src lint-imports` runs
- THEN all contracts are kept

### Requirement: Violations fail with a fix

An import from domain to infrastructure SHALL fail the example's tool, and the output SHALL
name the rule and contain a fix instruction.

#### Scenario: domain imports infrastructure (Python)
- GIVEN shop/domain/order.py imports shop.infrastructure.repository
- WHEN lint-imports runs
- THEN it fails with "Domain must not import infrastructure (fix:" and the import chain

#### Scenario: domain imports infrastructure (TypeScript)
- GIVEN src/domain/order.ts imports src/infrastructure
- WHEN depcruise runs with --output-type err-long
- THEN it fails with "domain-is-independent" and "Fix: define an interface in src/domain"

#### Scenario: Java, .NET and Go
- GIVEN the same violation injected in the Java, .NET or Go sample
- WHEN the framework CI job for that language runs

## Changes
- arch-test-examples
