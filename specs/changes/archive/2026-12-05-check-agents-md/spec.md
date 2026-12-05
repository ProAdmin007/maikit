# Spec delta: check-agents-md

Capability: agents-md

## ADDED Requirements

### Requirement: Length limit

The root AGENTS.md SHALL be at most `agents_md.max_lines` (default 80) lines and nested
ones at most `agents_md.nested_max_lines`.

#### Scenario: too long
- GIVEN a root AGENTS.md of 91 lines
- WHEN check-agents-md runs
- THEN it exits 1 with "the limit is 80" and "Fix: Shorten it"

### Requirement: Required and forbidden sections

The root AGENTS.md SHALL contain `Commands`, `Forbidden patterns` and `Specs and decisions`
headings, and no AGENTS.md SHALL contain overview-type sections.

#### Scenario: project structure section
- GIVEN an AGENTS.md with "## Project structure"
- WHEN check-agents-md runs
- THEN it fails saying the section restates what the code shows

### Requirement: Links resolve

Relative Markdown links outside code fences SHALL point to existing files.

#### Scenario: dead ADR link
- GIVEN a link to docs/adr/0007-gone.md that does not exist
- WHEN check-agents-md runs
- THEN it fails with the file, line number and a fix

### Requirement: Command sync

Every non-empty command in `agents_md.sync_commands` SHALL appear verbatim in the root AGENTS.md.

#### Scenario: lint command missing
- GIVEN commands.lint = "ruff check ." and an AGENTS.md without it
- WHEN check-agents-md runs
- THEN it fails naming commands.lint and the exact command

### Requirement: One source of truth

CLAUDE.md SHALL import `@AGENTS.md`; `.github/copilot-instructions.md` SHALL point to AGENTS.md.

#### Scenario: CLAUDE.md with its own rules
- GIVEN a CLAUDE.md without "@AGENTS.md"
- WHEN check-agents-md runs
- THEN it fails and tells to import AGENTS.md
