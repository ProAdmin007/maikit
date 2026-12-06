<h1 align="center">maikit: guardrails for AI coding agents</h1>

<p align="center"><strong>Keep AI-generated code maintainable: short rules for agents, specs and decisions humans can read, and checks that cannot be skipped.</strong></p>

<p align="center">
  <a href="https://github.com/ProAdmin007/maikit/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/ProAdmin007/maikit/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/ProAdmin007/maikit/releases"><img alt="Release" src="https://img.shields.io/github/v/release/ProAdmin007/maikit"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
  <a href="https://ko-fi.com/proadmin007"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-support-ff5e5b?logo=ko-fi&logoColor=white"></a>
</p>

<p align="center">
  <img src="docs/assets/maikit-overview.svg" alt="maikit: five layers (rules for agents, specs, decisions, enforcement, humans and metrics) and the gates every change passes: hooks, pre-commit, CI and human review" width="100%">
</p>

maikit is a small, open-source, tool-independent kit you install into a repository so that code
written with AI coding agents (Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI, ...)
stays maintainable. It combines a checked `AGENTS.md`, spec-driven development, architecture
decision records (ADRs), architecture tests and AI quality gates in Claude Code hooks, pre-commit
and GitHub Actions, for Python, TypeScript/JavaScript, Java, .NET and Go:

- agents get **short, specific rules and context**, so they write code that fits the existing
  architecture and conventions;
- **humans stay in control**: every change traces back to a spec or decision a person can read,
  and what must hold is checked by machines, not by hope.

## Why

Teams that build with agents hit the same wall: code grows faster than people understand it
("comprehension debt"), duplication rises and refactoring falls (GitClear), and agents quietly
cross architecture boundaries. Instruction files alone do not fix this: agents treat them as
suggestions, and long generic ones cost more than they help (Gloaguen et al., ICLR 2026).
maikit's answer: **enforcement over instruction**, and **instructions short enough to matter**.

| Layer | What you get |
|---|---|
| 1. Rules for agents | `AGENTS.md` (at most 80 lines, checked), `CLAUDE.md` importing it, pointers for Cursor and Copilot |
| 2. Specs | `specs/constitution.md`, change folders (proposal, testable scenarios, tasks), current specs, a quick path for small fixes |
| 3. Decisions | ADRs with an enforced status lifecycle; superseded ADRs must point to their successor |
| 4. Enforcement | Claude Code hooks, pre-commit, CI workflow, architecture tests for Python, TS/JS, Java, .NET and Go |
| 5. Humans and metrics | PR template ("explain it in your own words"), `/explain-change`, outcome metrics instead of lines of code |

Details: [docs/concepts.md](docs/concepts.md).

## How it works, explained at three levels

<details>
<summary><strong>For IT managers: what it does, what it costs, what it does not do</strong></summary>

**The problem.** AI agents make code cheap to write, not cheap to own. Without guardrails you get
code nobody on the team understands, more duplication, eroding architecture and errors that are
silently swallowed. The bill arrives later, as rework and incidents.

**What maikit does.** It writes the team's rules into the repository and lets machines enforce
them at four gates: while the agent works, at every commit, in CI, and in a human pull request
review. Every feature or fix links to a short written spec or decision, so you can always see
*why* code changed.

**What you get.**
- The same quality bar for every developer and every AI tool (Claude Code, Codex, Cursor, Copilot).
- An audit trail: specs and architecture decision records (ADRs) live next to the code.
- Onboarding material as a by-product: new people read the decisions instead of guessing.

**Cost and risk.**
- About one afternoon to install per repository, then a few weeks to get used to the workflow.
- Open source (MIT), no SaaS, no accounts, no licence fees. Checks run on developer machines and
  in your own CI; no code leaves your environment.
- Easy to remove: delete `.maikit/`; the specs and decisions stay as documentation.

**What to measure.** Rework rate, change failure rate and how often the spec is skipped; not lines
of code or the share of AI-written code. See [docs/metrics.md](docs/metrics.md).

**What it does not do.** It is not a security product and it does not replace review. Turn on
branch protection on the server: that is the gate nobody can skip.

</details>

<details>
<summary><strong>For junior developers: your day with maikit</strong></summary>

**Read first:** `AGENTS.md` (the exact commands and what is forbidden) and
`specs/constitution.md` (the principles). Your AI agent reads the same files.

**A new feature.**
1. `.maikit/scripts/maikit spec new <id>` (in Claude Code: `/spec-new`).
2. Fill `specs/changes/<id>/`: `proposal.md` (why), `spec.md` (scenarios: GIVEN / WHEN / THEN),
   `tasks.md` (small steps). Get it reviewed before you write code.
3. Build it task by task. Every scenario gets a test.

**A small bug fix.** No spec needed. Put a line in the commit message:
`Quick-path: off-by-one in the page counter`.

**What happens automatically.**
- You or the agent edit a file: it is formatted and linted right away (Claude Code).
- The agent wants to stop: the fast tests run first.
- You commit: secrets scan, lint, error-masking, duplication and AGENTS.md checks run, and the
  commit message must name a spec, an ADR or a quick path:
  ```text
  feat: export orders as CSV

  Spec: specs/changes/order-export
  ```
- You open a pull request: the template asks you to explain the change in your own words. CI runs
  everything again.

**When something fails,** read the `Fix:` line: it says exactly what to do. Do not use
`--no-verify` and do not weaken a test or rule: CI runs the same checks and fails anyway.

**When a command is blocked,** it was destructive (force push to `main`, `rm -rf /`). Commands
that throw away local work (`git reset --hard`, `git clean -f`) ask you first.

**When you disagree with the architecture,** propose a change instead of working around it:
`.maikit/scripts/maikit adr new "<title>"`.

</details>

<details>
<summary><strong>For senior developers: the mechanics and the design choices</strong></summary>

**One source of truth.** `.maikit/config.toml` holds the commands (`setup`, `format`, `lint`,
`test`, `test_fast`, `arch`), the per-file `[[on_edit]]` rules and every threshold. Hooks,
pre-commit and CI all read it, and `check-agents-md` fails when `AGENTS.md` lists different
commands, so the instructions and the gates cannot drift apart.

**Defence in depth.** The same checks run at four layers with different guarantees:

| Layer | Runs for | Can be skipped? |
|---|---|---|
| Claude Code hooks | Claude Code only, on every edit and stop | yes; fast feedback, not a boundary |
| pre-commit | every tool and human, locally | yes (`--no-verify`) |
| CI (`ai-quality-gates.yml`) | every push and PR | no, once checks are required |
| Branch protection | the server | no |

**Hooks.** `PreToolUse` on Bash splits the command into segments and recurses into `bash -c`,
`eval`, `$(...)` and backticks (up to 4 levels); exit 2 blocks and feeds the reason and `Fix:`
back to the agent, a `permissionDecision: "ask"` asks the human. `PostToolUse` runs the matching
`on_edit` commands on the edited file and returns their output on failure. `Stop` runs
`test_fast` once and honours `stop_hook_active` to avoid loops. Hooks run local tools only and
never download anything.

**Checks.** Bash entry points over a Python 3.11 standard-library package (no dependencies to
install), every failure printing a `Fix:` line. Error masking uses the AST for Python and patterns
for other languages; the baseline keys findings on file, problem and normalised code (with counts),
not on line numbers, so moving code does not break it. Duplication uses pinned jscpd on code
formats only; it is skipped locally without Node.js and mandatory when `CI` is set.

**Traceability and decisions.** `check-spec-links` validates commit ranges and PR bodies:
`feat`/`fix`/`refactor`/`perf` need `Spec:`, `ADR-NNNN` or a `Quick-path:` (diffs up to 100
lines). `check-adr` enforces the status lifecycle, requires superseded ADRs to link to an accepted
successor that links back, and rejects references to superseded ADRs from `AGENTS.md`, the
constitution and current specs.

**Architecture as tests.** `commands.arch` runs import-linter, dependency-cruiser, ArchUnit,
NetArchTest or arch-go; each rule's message names the ADR it enforces. Changing a rule means
changing an ADR.

**Ownership model.** Files in `.maikit/` belong to the kit and are replaced by
`install.sh --upgrade`. `AGENTS.md`, ADRs, specs, `config.toml` and the baseline belong to the team
and are never overwritten; conflicts are written as `*.kit-new`.

**Known limits.** The Bash hook does not read scripts that a command executes; non-Python error
masking is pattern-based; metrics are recommended, not computed.

</details>

## Quickstart

Requirements: bash (Git Bash on Windows), git and Python 3.11+. Node.js is optional locally (it
runs the duplication check; without it the check is skipped locally and enforced in CI).

```sh
git clone --branch v0.1.0 https://github.com/ProAdmin007/maikit.git
cd your-project
../maikit/install.sh --dry-run      # preview: detected languages and files
../maikit/install.sh                # install (never overwrites; writes *.kit-new instead)
pip install pre-commit==4.7.0 && pre-commit install
pre-commit run --all-files
```

Then read the generated `AGENTS.md`, check the commands in `.maikit/config.toml`, and open a
pull request that accepts `docs/adr/NNNN-adopt-maikit.md`. The
[adoption guide](docs/adoption-guide.md) walks through an existing codebase step by step.

| Situation | Command |
|---|---|
| Existing codebase with many swallowed errors | `.maikit/scripts/check-error-masking.sh --update-baseline` (known findings are accepted, new ones fail) |
| New maikit version | `../maikit/install.sh --upgrade` (updates only kit files in `.maikit/`; AGENTS.md, ADRs, specs and config stay yours) |
| Pick agent integrations or languages | `--tools claude,codex,cursor,copilot`, `--lang python,typescript,java,dotnet,go` |

## What it checks

| Check | Catches |
|---|---|
| `check-agents-md` | AGENTS.md over 80 lines, missing sections, overview sections, dead links, commands that differ from what CI runs |
| `check-adr` | missing or invalid status, superseded without a live successor, numbering gaps, references to superseded ADRs |
| `check-spec-links` | `feat`/`fix` commits and PRs without a spec/ADR link or a justified quick path |
| `check-error-masking` | empty `catch`/`except`, `.catch(() => {})`, `except: pass`, `_ = err` (with an optional baseline) |
| `check-duplication` | duplicated code above a threshold (pinned jscpd, code formats only) |
| hooks | unformatted or unlinted edits, failing fast tests at stop, `rm -rf /`, force push to main, also inside `bash -c "..."` |
| architecture tests | domain importing infrastructure, broken layers (import-linter, dependency-cruiser, ArchUnit, NetArchTest, arch-go) |

Every failure says what is wrong and how to fix it, so an agent can act on it directly:

```text
maikit check-error-masking: 1 problem(s) found

ERROR src/inventory/service/sync.py:4: `except Exception:` with an empty body swallows the error: `except Exception:`
  Fix: Handle the error: log it with context, re-raise/wrap it, or return an explicit error value.
       If ignoring it is truly intended, say why on that line: `# maikit: allow-error-masking <reason>`.
```

> [!IMPORTANT]
> The Claude Code Bash hook is a guardrail against accidents, not a security boundary. Protect
> `main` on the server as well: enable **branch protection** (no force pushes, required pull
> requests and required status checks for the AI quality gates). That is the real protection.

## The workflow

Spec, tasks, code, review, archive: see [docs/workflow.md](docs/workflow.md). In Claude Code:
`/spec-new`, `/spec-apply`, `/spec-archive`, `/adr-new`, `/explain-change`. Which signals to
measure, and which not: [docs/metrics.md](docs/metrics.md).

## This repository

maikit is built with maikit: see [AGENTS.md](AGENTS.md), the [constitution](specs/constitution.md),
the [ADRs](docs/adr/) and the archived changes in [specs/changes/archive/](specs/changes/archive/).
Two example projects show the result: [examples/python-service](examples/python-service) and
[examples/typescript-app](examples/typescript-app); their tests prove that an architecture
violation, an empty catch, duplicated code and an oversized AGENTS.md are each caught.
Changes per version: [CHANGELOG.md](CHANGELOG.md).

Development: `pip install -r requirements-dev.txt && npm ci`, then `python -m pytest -q`.

## FAQ

**How do I keep AI-generated code maintainable?**
Give agents short, specific rules instead of long generic ones, make every change trace back to a
spec or decision, and enforce what must hold with deterministic checks (hooks, pre-commit, CI)
instead of instructions. That is what maikit installs.

**What should go in AGENTS.md?**
Only what an agent cannot learn from the code: exact commands, forbidden patterns, and where specs
and ADRs live. No repository overview. `check-agents-md` keeps it under 80 lines and in sync with
the commands CI runs.

**Does it work with Cursor, Copilot and Codex, or only Claude Code?**
All of them. They read `AGENTS.md` (Cursor and Copilot via a pointer file); pre-commit and CI
enforce the same rules for every tool. Claude Code additionally gets hooks that check each edit.

**Can I add it to an existing codebase?**
Yes. The installer never overwrites files, and a baseline accepts existing swallowed errors so only
new ones fail. See the [adoption guide](docs/adoption-guide.md).

## Limitations

- Error-masking detection is exact for Python (AST) and pattern-based for other languages; it
  finds empty handlers, not subtle cases such as logging at debug level and continuing.
- The Bash hook does not read scripts that a command executes (`bash deploy.sh`).
- maikit recommends outcome metrics but does not compute them.

## Nederlandse samenvatting

maikit is een kleine, tool-onafhankelijke kit die je in een repository installeert, zodat code
die met AI-agents is geschreven onderhoudbaar blijft. Agents krijgen een korte, gecontroleerde
`AGENTS.md` met exacte commando's, verboden patronen en verwijzingen naar specs en ADR's. Wat
echt moet gebeuren (formatteren, linten, testen, architectuurregels, secret scanning, geen
ingeslikte fouten, beperkte duplicatie) wordt afgedwongen met Claude Code-hooks, pre-commit en
CI, zodat ook Cursor, Copilot en Codex gedekt zijn. Elke wijziging verwijst naar een spec of
beslissing die een mens kan lezen, en pull requests vragen om een uitleg in eigen woorden.
Installeren: `install.sh --dry-run` en daarna `install.sh` in je project; bestaande bestanden
worden nooit overschreven. Bijwerken naar een nieuwe versie: `install.sh --upgrade`. Bestaande
codebase? Leg huidige meldingen vast met `check-error-masking.sh --update-baseline`, zodat
alleen nieuwe fouten blokkeren. Zet daarnaast branch protection aan op GitHub: dat blijft de
echte bescherming van `main`.

## ☕ Support

If maikit saves your team some debugging, you can buy me a coffee:

<a href="https://ko-fi.com/proadmin007"><img alt="Buy me a coffee on Ko-fi" src="https://ko-fi.com/img/githubbutton_sm.svg"></a>

## License

[MIT](LICENSE)
