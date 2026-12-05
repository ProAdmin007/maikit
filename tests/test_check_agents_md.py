"""Scenarios from the check-agents-md change."""

from conftest import Project

GOOD = """
# AGENTS.md

## Commands
- Test: `pytest -q`

## Forbidden patterns
- No print debugging.

## Specs and decisions
- ADRs: [docs/adr/](docs/adr/)
"""


def good_project(p: Project) -> Project:
    p.write("AGENTS.md", GOOD)
    p.write("docs/adr/README.md", "ADRs\n")
    return p


def check(p: Project):
    return p.script("check-agents-md.sh")


def test_good_agents_md_passes(project: Project):
    res = check(good_project(project))
    assert res.code == 0, res.output
    assert "OK" in res.stdout


def test_missing_root_agents_md(project: Project):
    res = check(project)
    assert res.code == 1
    assert "no root AGENTS.md" in res.stderr and "Fix:" in res.stderr


def test_too_long_agents_md_fails_with_fix(project: Project):
    good_project(project)
    project.write("AGENTS.md", GOOD + "\n".join(f"- rule {i}" for i in range(80)) + "\n")
    res = check(project)
    assert res.code == 1
    assert "the limit is 80" in res.stderr
    assert "Fix: Shorten it" in res.stderr


def test_limit_is_configurable_and_applies_to_nested_files(project: Project):
    good_project(project)
    project.config("[agents_md]\nnested_max_lines = 3\n")
    project.write("packages/api/AGENTS.md", "# API\n\n- a\n- b\n")
    res = check(project)
    assert res.code == 1
    assert "packages/api/AGENTS.md: 4 lines; the limit is 3" in res.stderr


def test_nested_agents_md_needs_no_required_sections(project: Project):
    good_project(project)
    project.write("packages/api/AGENTS.md", "# API rules\n\n- Never call the DB from handlers.\n")
    assert check(project).code == 0


def test_missing_required_section(project: Project):
    good_project(project)
    project.write("AGENTS.md", GOOD.replace("## Forbidden patterns", "## Things"))
    res = check(project)
    assert res.code == 1
    assert "required section '## Forbidden patterns' is missing" in res.stderr


def test_overview_section_is_rejected(project: Project):
    good_project(project)
    project.write("AGENTS.md", GOOD + "\n## Project structure\n- src/ has code\n")
    res = check(project)
    assert res.code == 1
    assert "restates what the code already shows" in res.stderr


def test_dead_link_is_reported_with_line(project: Project):
    good_project(project)
    project.write("AGENTS.md", GOOD + "- See [ADR 7](docs/adr/0007-gone.md)\n")
    res = check(project)
    assert res.code == 1
    assert "AGENTS.md:11: dead link to 'docs/adr/0007-gone.md'" in res.stderr


def test_links_in_code_fences_and_urls_are_ignored(project: Project):
    good_project(project)
    extra = "\n```\n[x](nope.md)\n```\n- [site](https://example.com) and [top](#commands)\n"
    project.write("AGENTS.md", GOOD + extra)
    assert check(project).code == 0


def test_command_out_of_sync_with_config(project: Project):
    good_project(project)
    project.config('[commands]\ntest = "pytest -q"\nlint = "ruff check ."\n')
    res = check(project)
    assert res.code == 1
    assert "commands.lint = `ruff check .`" in res.stderr
    assert "commands.test" not in res.stderr


def test_claude_md_must_import_agents_md(project: Project):
    good_project(project)
    project.write("CLAUDE.md", "# Rules\n- use tabs\n")
    res = check(project)
    assert res.code == 1 and "does not import AGENTS.md" in res.stderr
    project.write("CLAUDE.md", "@AGENTS.md\n")
    assert check(project).code == 0


def test_copilot_instructions_must_point_to_agents_md(project: Project):
    good_project(project)
    project.write(".github/copilot-instructions.md", "Use tabs.\n")
    res = check(project)
    assert res.code == 1 and "does not point to AGENTS.md" in res.stderr
