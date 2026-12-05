# Changelog

All notable changes to maikit. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/). Each entry links to the archived
spec change that describes it in `specs/changes/archive/`.

## [0.1.0] - 2026-12-05

First release.

### Added

- `install.sh`: language detection (Python, TypeScript/JavaScript, Java, .NET, Go), `--dry-run`,
  `--force`, `--tools`, `--lang`; idempotent, writes `*.kit-new` instead of overwriting, never
  writes outside the target (`installer`).
- `install.sh --upgrade`: updates only kit-owned files in `.maikit/` and removes obsolete ones
  (`installer-upgrade`).
- `check-agents-md`: length limit, required and forbidden sections, dead links, command sync with
  `.maikit/config.toml`, CLAUDE.md/Copilot pointers (`check-agents-md`).
- `check-adr` and `maikit adr new`: status lifecycle, live successor links, numbering, no
  references to superseded ADRs (`check-adr`).
- `check-spec-links`: commits, commit ranges and pull requests link to a spec or ADR, or use a
  justified quick path (`check-spec-links`).
- `check-error-masking`: empty catch/except and discarded errors in Python (AST), JS/TS, Java,
  C#, Kotlin, Scala, PHP, Swift, Dart and Go (`check-error-masking`), with a baseline for
  existing codebases via `--update-baseline` (`error-masking-baseline`).
- `check-duplication`: pinned jscpd 5.4.3, code formats only; skipped locally without Node.js,
  mandatory in CI (`check-duplication`, `optional-node-locally`).
- `maikit run`, `maikit on-edit` and Claude Code hooks: format and lint on edit, fast tests at
  stop, block or ask for destructive Bash commands, including commands wrapped in `bash -c`,
  `eval` and subshells (`enforcement-hooks`, `hook-nested-shells`).
- `maikit spec new` / `maikit spec archive` (`core-cli`).
- Templates: AGENTS.md, CLAUDE.md, constitution, ADRs, spec changes, slash commands, pre-commit,
  CI workflow, PR template.
- Fitness-function examples for import-linter, dependency-cruiser, ArchUnit, NetArchTest and
  arch-go (`arch-test-examples`).
- Example projects `examples/python-service` and `examples/typescript-app` with end-to-end
  tests for every violation type (`examples`).

[0.1.0]: https://github.com/ProAdmin007/maikit/releases/tag/v0.1.0
