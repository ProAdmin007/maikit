# Capability: adr

Architecture Decision Records: status, successor links, numbering, stale references.

## Requirements

### Requirement: Valid status and date

Every ADR SHALL have a status from `adr.statuses` (default proposed, accepted, superseded,
deprecated) and a `Date: YYYY-MM-DD`.

#### Scenario: ADR without status
- GIVEN docs/adr/0001-x.md without a Status line
- WHEN check-adr runs
- THEN it exits 1 with "has no status" and "Fix: Add '- Status:"

### Requirement: Live successor links

A superseded ADR SHALL name an existing, accepted (or itself superseded) successor via
`Superseded by:`, and the successor SHALL list it under `Supersedes:`. An accepted ADR that
supersedes another SHALL force that one to status superseded.

#### Scenario: superseded without successor
- GIVEN an ADR with status superseded and no Superseded by line
- WHEN check-adr runs
- THEN it fails and explains how to add the successor link

### Requirement: Numbering

ADR files SHALL be named `NNNN-kebab-title.md`, numbered from 0001 without gaps or duplicates,
and the heading number SHALL match the file name. 0000 is the template.

#### Scenario: gap
- GIVEN ADR-0001 and ADR-0003
- WHEN check-adr runs
- THEN it fails with "ADR-0002 missing"

### Requirement: No stale references

AGENTS.md, the constitution and specs/current SHALL NOT refer to a superseded ADR unless the
same line names its current successor.

#### Scenario: AGENTS.md points to a superseded ADR
- GIVEN ADR-0001 superseded by ADR-0002 and AGENTS.md saying "Follow ADR-0001"
- WHEN check-adr runs
- THEN it fails with the line number and "Point to ADR-0002 instead"

### Requirement: New ADRs

`maikit adr new "<title>"` SHALL create the next-numbered ADR with status proposed and
today's date; `--supersedes N` SHALL add `Supersedes: ADR-N`.

#### Scenario: create
- GIVEN ADR-0001 exists
- WHEN `maikit adr new "Use PostgreSQL"` runs

## Changes
- check-adr
