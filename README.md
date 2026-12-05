# maikit: maintainable AI-generated code

[![CI](https://github.com/ProAdmin007/maikit/actions/workflows/ci.yml/badge.svg)](https://github.com/ProAdmin007/maikit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-support-ff5e5b?logo=ko-fi&logoColor=white)](https://ko-fi.com/proadmin007)

maikit is a small, tool-independent kit you install into a repository so that code written
with AI agents (Claude Code, Codex, Cursor, Copilot, Gemini CLI, ...) stays maintainable. It
does two things at once:

- it gives agents **short, specific rules and context**, so they write code that fits the
  existing architecture and conventions;
- it keeps **humans in control**: every change traces back to a spec or decision a person
  can read, and what must hold is checked by machines, not by hope.

## Why

Teams that build with agents hit the same wall: code grows faster than people understand it
("comprehension debt"), duplication rises and refactoring falls (GitClear), and agents
quietly cross architecture boundaries. Instruction files alone do not fix this: agents treat
them as suggestions, and long generic ones cost more than they help
(Gloaguen et al., ICLR 2026). maikit's answer: **enforcement over instruction**, and
**instructions short enough to matter**.

## The five layers

| Layer | What you get |
|---|---|
| 1. Rules for agents | `AGENTS.md` (at most 80 lines, checked), `CLAUDE.md` importing it, pointers for Cursor and Copilot |
| 2. Specs | `specs/constitution.md`, change folders (proposal, testable scenarios, tasks), current specs, a quick path for small fixes |
| 3. Decisions | ADRs with an enforced status lifecycle; superseded ADRs must point to their successor |
| 4. Enforcement | Claude Code hooks, pre-commit, CI workflow, architecture tests for Python, TS/JS, Java, .NET and Go |
| 5. Humans and metrics | PR template ("explain it in your own words"), `/explain-change`, outcome metrics instead of lines of code |

Details: [docs/concepts.md](docs/concepts.md).

## Quickstart

Requirements: bash (Git Bash on Windows), git, Python 3.11+, and Node.js for the duplication check.

```sh
git clone https://github.com/ProAdmin007/maikit.git
cd your-project
../maikit/install.sh --dry-run      # preview: detected languages and files
../maikit/install.sh                # install (never overwrites; writes *.kit-new instead)
pip install pre-commit==4.7.0 && pre-commit install
pre-commit run --all-files
```

Then read the generated `AGENTS.md`, check the commands in `.maikit/config.toml`, and open a
pull request that accepts `docs/adr/NNNN-adopt-maikit.md`. The
[adoption guide](docs/adoption-guide.md) walks through an existing codebase step by step.

Options: `--target DIR`, `--dry-run`, `--force`, `--tools claude,codex,cursor,copilot`,
`--lang python,typescript,java,dotnet,go`.

## What it checks

| Check | Catches |
|---|---|
| `check-agents-md` | AGENTS.md over 80 lines, missing sections, overview sections, dead links, commands that differ from what CI runs |
| `check-adr` | missing or invalid status, superseded without a live successor, numbering gaps, references to superseded ADRs |
| `check-spec-links` | `feat`/`fix` commits and PRs without a spec/ADR link or a justified quick path |
| `check-error-masking` | empty `catch`/`except`, `.catch(() => {})`, `except: pass`, `_ = err` |
| `check-duplication` | duplicated code above a threshold (pinned jscpd) |
| hooks | unformatted/unlinted edits, failing fast tests at stop, `rm -rf /`, force push to main |
| architecture tests | domain importing infrastructure, broken layers (import-linter, dependency-cruiser, ArchUnit, NetArchTest, arch-go) |

Every failure says what is wrong and how to fix it, so an agent can act on it directly:

```text
maikit check-error-masking: 1 problem(s) found

ERROR src/inventory/service/sync.py:4: `except Exception:` with an empty body swallows the error: `except Exception:`
  Fix: Handle the error: log it with context, re-raise/wrap it, or return an explicit error value.
       If ignoring it is truly intended, say why on that line: `# maikit: allow-error-masking <reason>`.
```

## The workflow

Spec, tasks, code, review, archive: see [docs/workflow.md](docs/workflow.md). In Claude
Code: `/spec-new`, `/spec-apply`, `/spec-archive`, `/adr-new`, `/explain-change`. Which
signals to measure, and which not: [docs/metrics.md](docs/metrics.md).

## This repository

maikit is built with maikit: see [AGENTS.md](AGENTS.md), the
[constitution](specs/constitution.md), the [ADRs](docs/adr/) and the archived changes in
[specs/changes/archive/](specs/changes/archive/). Two example projects show the result:
[examples/python-service](examples/python-service) and
[examples/typescript-app](examples/typescript-app); their tests prove that an architecture
violation, an empty catch, duplicated code and an oversized AGENTS.md are each caught.

Development: `pip install -r requirements-dev.txt && npm ci`, then `python -m pytest -q`.

## Limitations

- Error-masking detection is exact for Python (AST) and pattern-based for other languages;
  it finds empty handlers, not subtle cases such as logging at debug level and continuing.
- The Bash hook is a guardrail against accidents, not a sandbox.
- maikit recommends outcome metrics but does not compute them.

## Nederlandse samenvatting

maikit is een kleine, tool-onafhankelijke kit die je in een repository installeert, zodat
code die met AI-agents is geschreven onderhoudbaar blijft. Agents krijgen een korte,
gecontroleerde `AGENTS.md` met exacte commando's, verboden patronen en verwijzingen naar
specs en ADR's. Wat echt moet gebeuren (formatteren, linten, testen, architectuurregels,
secret scanning, geen ingeslikte fouten, beperkte duplicatie) wordt afgedwongen met Claude
Code-hooks, pre-commit en CI, zodat ook Cursor, Copilot en Codex gedekt zijn. Elke wijziging
verwijst naar een spec of beslissing die een mens kan lezen, en pull requests vragen om een
uitleg in eigen woorden. Installeren: `install.sh --dry-run` en daarna `install.sh` in je
project; bestaande bestanden worden nooit overschreven.

## ☕ Support

If maikit saves your team some debugging, you can buy me a coffee:

<a href="https://ko-fi.com/proadmin007"><img alt="Buy me a coffee on Ko-fi" src="https://ko-fi.com/img/githubbutton_sm.svg"></a>

## License

[MIT](LICENSE)
