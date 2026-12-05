# Spec delta: self-enforcement

Capability: self-enforcement

## ADDED Requirements

### Requirement: Gates on every commit

`pre-commit run --all-files` on maikit itself SHALL run gitleaks and every maikit check, and pass.

#### Scenario: secret in a staged file
- GIVEN a staged file containing a GitHub token
- WHEN pre-commit runs
- THEN the gitleaks hook fails with rule github-pat

### Requirement: CI covers what developers cannot run locally

CI SHALL run the full test suite on Linux and Windows and SHALL, for each of the Java, .NET and
Go examples, require the clean sample to pass and an injected domain-to-infrastructure
dependency to fail.

#### Scenario: Java violation in CI
- GIVEN a domain class referencing infrastructure in arch-tests/java
- WHEN the arch-java job runs `mvn test`
- THEN the build fails and the output contains "Fix: define an interface in the domain"

### Requirement: Generated files use LF

Files created by `maikit spec new` and `maikit adr new` SHALL use LF line endings on every platform.

#### Scenario: Windows
- GIVEN Windows
- WHEN `maikit spec new add-export` runs
- THEN the created files contain no carriage returns

## MODIFIED Requirements

## REMOVED Requirements
