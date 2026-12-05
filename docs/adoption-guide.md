# Adoption guide: introducing maikit into an existing codebase

Plan for one afternoon to install, and a few weeks for the team to get used to the
workflow. Do it in a pull request, like any other change.

## Prerequisites

- bash (Git Bash on Windows), git, Python 3.11 or newer
- Optional: Node.js for running the duplication check locally (without it the check is
  skipped locally with a warning; pre-commit and CI install jscpd and always enforce it)
- The project's own tools on `PATH` (ruff, pytest, npm, go, dotnet, mvn, ...)

## Steps

1. **Branch and preview.**
   ```sh
   git switch -c adopt-maikit
   /path/to/maikit/install.sh --dry-run
   ```
   Check the detected languages and the files it will create. Use `--lang` to override the
   detection, and `--tools` to choose agent integrations (default: claude, codex, cursor, copilot).

2. **Install.** `/path/to/maikit/install.sh`. Existing files are never overwritten: if you
   already have, for example, a `.pre-commit-config.yaml`, the kit's version is written to
   `.pre-commit-config.yaml.kit-new`. Merge it by hand and delete the `.kit-new` file.

3. **Check the commands.** Open `.maikit/config.toml`. These commands are what hooks, pre-commit
   and CI will run. Fix any that do not match how your project works, and make the same change
   in `AGENTS.md` (`check-agents-md` fails until both match). Keep `test_fast` under a minute;
   the Stop hook runs it.

4. **Write AGENTS.md for your project.** Add the forbidden patterns that are specific and not
   obvious ("No SQL outside `src/db/`", "Never call the payment API from tests"). Do not add an
   overview of the repository; agents read the code. Monorepo: add a short nested `AGENTS.md` in
   a package only for rules that differ there.

5. **Record the architecture you have.** Write ADRs (`maikit adr new`, then set them to
   `accepted` in review) for the boundaries that already exist and matter. Do not write ADRs
   for every past decision; start with the ones agents are most likely to break.

6. **Turn the boundaries into tests.** Start from `.maikit/arch-tests/<language>/README.md`,
   copy the example config to the repository root, adapt it, set `commands.arch` and the same
   line in AGENTS.md. Name the ADR in each rule's message.

7. **Set baselines.** Run the checks:
   ```sh
   .maikit/scripts/check-duplication.sh
   .maikit/scripts/check-error-masking.sh
   ```
   Set `[duplication] max_percentage` just above today's value and plan to lower it. For
   swallowed errors in existing code, record a baseline once:
   ```sh
   .maikit/scripts/check-error-masking.sh --update-baseline
   ```
   Commit `.maikit/error-masking-baseline.json`. Known findings are accepted, new ones fail.
   Fix old findings over time and run `--update-baseline` again to shrink the file. See
   [metrics.md](metrics.md).

8. **Turn on the gates.**
   ```sh
   pip install pre-commit==4.7.0 && pre-commit install
   pre-commit run --all-files
   ```
   Push the branch: `.github/workflows/ai-quality-gates.yml` repeats all checks in CI.

9. **Open the pull request.** In review, set `docs/adr/NNNN-adopt-maikit.md` to `accepted`.
   The PR description uses the new template; link that ADR.

10. **Start with the next change, not the past.** Do not reverse-engineer specs for the whole
    system. Write `specs/changes/<id>/` for the next feature; `specs/current/` grows one
    capability at a time as changes are archived.

## Tools without hooks

Cursor, Copilot and Codex read `AGENTS.md` (Cursor and Copilot via a pointer file), but they
do not run Claude Code hooks. pre-commit and CI enforce the same rules for every tool.

## Upgrading and removing

- **Upgrade:** check out the new maikit version and run `install.sh --upgrade`. It updates only
  kit-owned files in `.maikit/` (scripts, arch-test examples, ruff.toml) and removes obsolete
  ones; AGENTS.md, ADRs, specs, `config.toml` and the baseline stay as they are. Preview with
  `--upgrade --dry-run`; see template changes for team-owned files with `--dry-run`.
- **Remove:** delete `.maikit/`, the hooks in `.claude/settings.json`, the maikit hooks in
  `.pre-commit-config.yaml` and `.github/workflows/ai-quality-gates.yml`. Keep `AGENTS.md`,
  `specs/` and `docs/adr/`: they are your project's documentation.

## Common problems

| Symptom | Cause and fix |
|---|---|
| `Python 3.11 or newer is required` | Install Python 3.11+, or set `MAIKIT_PYTHON` to the interpreter. |
| `check-duplication: SKIPPED locally` | Node.js/jscpd is missing; fine locally, CI enforces it. To run it: `npm install --save-dev jscpd@5.4.3`. |
| CI: `Executable ... is not executable` after committing on Windows | Git on Windows does not record the executable bit: `git update-index --chmod=+x .maikit/scripts/*.sh .maikit/scripts/maikit` and commit. |
| Hundreds of error-masking findings in old code | Record a baseline: `check-error-masking.sh --update-baseline` (step 7). |
| Your linter complains about `.maikit/` files | ruff is handled by `.maikit/ruff.toml`; exclude `.maikit/` in other linters' config. |
| The Stop hook takes too long | Point `commands.test_fast` at a fast subset of the tests. |
| `post-edit: skipped ... command not found` | The formatter or linter is not installed locally; CI still checks. |
