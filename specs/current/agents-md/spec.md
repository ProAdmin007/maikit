# Capability: agents-md

Checks that keep AGENTS.md files short, specific, linked and in sync.

## Requirements

### Requirement: Length limit

The root AGENTS.md SHALL be at most `agents_md.max_lines` (default 80) lines and nested
ones at most `agents_md.nested_max_lines`.

### Requirement: Required and forbidden sections

The root AGENTS.md SHALL contain `Commands`, `Forbidden patterns` and `Specs and decisions`
headings, and no AGENTS.md SHALL contain overview-type sections.

### Requirement: Links resolve

Relative Markdown links outside code fences SHALL point to existing files.

### Requirement: Command sync

Every non-empty command in `agents_md.sync_commands` SHALL appear verbatim in the root AGENTS.md.

### Requirement: One source of truth

CLAUDE.md SHALL import `@AGENTS.md`; `.github/copilot-instructions.md` SHALL point to AGENTS.md.

## Changes
- check-agents-md
