# Workflow: spec, tasks, code, review, archive

This is the day-to-day loop with maikit. Commands assume the kit is installed in
`.maikit/`; Claude Code users can use the slash commands shown in brackets.

## 1. Decide the path

| Change | Path |
|---|---|
| Bug fix or small change, at most 100 changed lines, no behaviour design needed | Quick path: commit with `Quick-path: <reason>` |
| New or changed behaviour | Spec change (steps 2 to 6) |
| A new architectural choice, or a deviation from an accepted ADR | ADR first (step 2b) |

## 2. Write the change (`/spec-new <id> <goal>`)

```sh
.maikit/scripts/maikit spec new add-order-export
```

Fill `specs/changes/add-order-export/`:

- `proposal.md`: why, what changes, out of scope, impact (new dependencies are justified here).
- `spec.md`: `Capability: <name>` and requirements with GIVEN/WHEN/THEN scenarios. Every
  scenario must be checkable by an automated test.
- `tasks.md`: small tasks, each ending with green tests.

Get the change reviewed (a pull request with only the spec is fine) before writing code.

### 2b. Propose an ADR (`/adr-new <title>`)

```sh
.maikit/scripts/maikit adr new "Use PostgreSQL for orders" --supersedes 3
```

The ADR starts as `proposed`. Only humans accept it. When an ADR that supersedes another is
accepted, set the old one to `Status: superseded` with `Superseded by: ADR-NNNN`;
`check-adr` fails until both sides are consistent.

## 3. Implement task by task (`/spec-apply <id>`)

For each task: write the test for its scenario, implement, run the tests, tick the box.
While an agent works, the hooks format and lint each edited file and run the fast tests
before it stops. Commit per task:

```text
feat: export orders as CSV

Spec: specs/changes/add-order-export
```

`check-spec-links` runs on every commit message and in CI. `docs`, `chore`, `ci`, `style`,
`test` and `build` commits need no link.

## 4. Review

Open a pull request. The template asks for:

- what and why, in the author's own words (not generated);
- the spec or ADR link (checked in CI);
- whether AI helped, and confirmation that the author understands every line;
- justification for new dependencies, and a check for swallowed errors and duplication.

Reviewers can run `/explain-change` for a briefing: intent, a map from files to scenarios,
where to look first, risks, and questions for the author.

## 5. Archive (`/spec-archive <id>`)

Merge the change's requirements into `specs/current/<capability>/spec.md` (append ADDED,
replace MODIFIED, delete REMOVED) and list the change id under `## Changes`, then:

```sh
.maikit/scripts/maikit spec archive add-order-export
```

It refuses while tasks are open or the current spec does not name the change, and otherwise
moves the folder to `specs/changes/archive/<date>-add-order-export/`.

## 6. What runs where

| Step | Claude Code hooks | pre-commit | CI |
|---|---|---|---|
| Edit a file | format + lint that file | | |
| Agent stops | fast tests | | |
| Bash command | block or ask for destructive commands | | |
| Commit | | secrets, format, lint, AGENTS.md, ADRs, error masking, duplication, spec link | |
| Pull request | | | all of the above + lint, tests, architecture tests, PR spec link |
