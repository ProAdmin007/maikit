"""Scenarios from the check-adr change."""

import shutil

from conftest import TEMPLATES, Project


def adr(p: Project, number: int, status: str, extra: str = "", title: str = "Decision") -> None:
    p.write(
        f"docs/adr/{number:04d}-decision-{number}.md",
        f"# ADR-{number:04d}: {title}\n\n- Status: {status}\n- Date: 2026-01-0{min(number, 9)}\n{extra}\n"
        "## Context\n\nx\n",
    )


def check(p: Project):
    return p.script("check-adr.sh")


def test_valid_adrs_pass(project: Project):
    adr(project, 1, "accepted")
    adr(project, 2, "superseded", "- Superseded by: ADR-0003\n")
    adr(project, 3, "accepted", "- Supersedes: ADR-0002\n")
    res = check(project)
    assert res.code == 0, res.output
    assert "3 ADR(s)" in res.stdout


def test_adr_without_status(project: Project):
    project.write("docs/adr/0001-x.md", "# ADR-0001: X\n\n- Date: 2026-01-01\n")
    res = check(project)
    assert res.code == 1
    assert "has no status" in res.stderr and "Fix: Add '- Status:" in res.stderr


def test_invalid_status(project: Project):
    adr(project, 1, "done")
    res = check(project)
    assert res.code == 1 and "invalid status 'done'" in res.stderr


def test_superseded_without_successor(project: Project):
    adr(project, 1, "superseded")
    res = check(project)
    assert res.code == 1
    assert "no 'Superseded by: ADR-NNNN'" in res.stderr


def test_superseded_by_missing_or_proposed_adr(project: Project):
    adr(project, 1, "superseded", "- Superseded by: ADR-0009\n")
    res = check(project)
    assert res.code == 1 and "ADR-0009, which does not exist" in res.stderr
    adr(project, 1, "superseded", "- Superseded by: ADR-0002\n")
    adr(project, 2, "proposed", "- Supersedes: ADR-0001\n")
    res = check(project)
    assert res.code == 1 and "whose status is 'proposed'" in res.stderr


def test_successor_must_link_back(project: Project):
    adr(project, 1, "superseded", "- Superseded by: ADR-0002\n")
    adr(project, 2, "accepted")
    res = check(project)
    assert res.code == 1
    assert "does not list ADR-0001 under 'Supersedes'" in res.stderr


def test_accepted_successor_requires_old_adr_marked_superseded(project: Project):
    adr(project, 1, "accepted")
    adr(project, 2, "accepted", "- Supersedes: ADR-0001\n")
    res = check(project)
    assert res.code == 1
    assert "0001-decision-1.md: is superseded by accepted ADR-0002" in res.stderr


def test_superseded_by_on_accepted_adr(project: Project):
    adr(project, 1, "accepted", "- Superseded by: ADR-0002\n")
    adr(project, 2, "accepted")
    res = check(project)
    assert res.code == 1 and "has 'Superseded by' but its status is 'accepted'" in res.stderr


def test_numbering_gaps_duplicates_and_names(project: Project):
    adr(project, 1, "accepted")
    adr(project, 3, "accepted")
    project.write("docs/adr/0003-other.md", "# ADR-0003: Other\n\n- Status: accepted\n- Date: 2026-01-01\n")
    project.write("docs/adr/my-decision.md", "# whatever\n")
    res = check(project)
    assert res.code == 1
    assert "ADR-0002 missing" in res.stderr
    assert "duplicate number" in res.stderr
    assert "my-decision.md: file name is not" in res.stderr


def test_heading_must_match_file_number(project: Project):
    project.write("docs/adr/0001-x.md", "# ADR-0004: X\n\n- Status: accepted\n- Date: 2026-01-01\n")
    res = check(project)
    assert res.code == 1 and "heading says ADR-0004" in res.stderr


def test_madr_front_matter_and_inline_superseded_status(project: Project):
    project.write("docs/adr/0001-a.md", "---\nstatus: accepted\ndate: 2026-01-01\n---\n# 1. A\n")
    project.write("docs/adr/0002-b.md", "# ADR-0002: B\n\n- Status: superseded by ADR-0003\n- Date: 2026-01-02\n")
    project.write(
        "docs/adr/0003-c.md", "# ADR-0003: C\n\n- Status: accepted\n- Date: 2026-01-03\n- Supersedes: ADR-0002\n"
    )
    assert check(project).code == 0


def test_agents_md_must_not_point_to_superseded_adr(project: Project):
    adr(project, 1, "superseded", "- Superseded by: ADR-0002\n")
    adr(project, 2, "accepted", "- Supersedes: ADR-0001\n")
    project.write("AGENTS.md", "## Specs and decisions\n- Follow ADR-0001 for errors.\n- ADR-0002 replaces ADR-0001.\n")
    res = check(project)
    assert res.code == 1
    assert "AGENTS.md:2: refers to ADR-0001, which is superseded by ADR-0002" in res.stderr
    assert "AGENTS.md:3" not in res.stderr


def test_adr_new_numbers_and_supersedes(project: Project):
    adr(project, 1, "accepted")
    shutil.copy(TEMPLATES / "adr" / "0000-template.md", project.root / "docs/adr/0000-template.md")
    res = project.maikit("adr", "new", "Use PostgreSQL for orders!", "--supersedes", "1")
    assert res.code == 0, res.output
    text = project.read("docs/adr/0002-use-postgresql-for-orders.md")
    assert text.startswith("# ADR-0002: Use PostgreSQL for orders!")
    assert "- Status: proposed" in text and "- Supersedes: ADR-0001" in text and "2026-12-05" in text
    assert check(project).code == 0
