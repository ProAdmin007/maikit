"""Scenarios from the core-cli change: CLI dispatch, config validation, spec new/archive."""

from conftest import Project


def test_help_lists_commands(project: Project):
    res = project.maikit("help")
    assert res.code == 0
    assert "spec new" in res.stdout


def test_unknown_command_explains_fix(project: Project):
    res = project.maikit("frobnicate")
    assert res.code == 2
    assert "Fix: run 'maikit help'" in res.stderr


def test_unknown_config_section_is_an_error(project: Project):
    project.config("[comands]\nlint = 'x'\n")
    res = project.maikit("spec", "new", "add-thing")
    assert res.code == 2
    assert "unknown section [comands]" in res.stderr
    assert "Fix:" in res.stderr


def test_invalid_toml_is_an_error(project: Project):
    project.config("[commands\n")
    res = project.maikit("spec", "new", "add-thing")
    assert res.code == 2
    assert "invalid TOML" in res.stderr


def test_spec_new_creates_change_from_template(spec_project: Project):
    res = spec_project.maikit("spec", "new", "add-export")
    assert res.code == 0, res.output
    for name in ("proposal.md", "spec.md", "tasks.md"):
        text = spec_project.read(f"specs/changes/add-export/{name}")
        assert "{{id}}" not in text
    assert "2026-12-05" in spec_project.read("specs/changes/add-export/proposal.md")


def test_spec_new_rejects_bad_and_duplicate_ids(spec_project: Project):
    bad = spec_project.maikit("spec", "new", "Add Export")
    assert bad.code == 1 and "kebab-case" in bad.stderr
    assert spec_project.maikit("spec", "new", "add-export").code == 0
    dup = spec_project.maikit("spec", "new", "add-export")
    assert dup.code == 1 and "already exists" in dup.stderr


def test_spec_new_is_not_blocked_by_archived_id_with_same_suffix(spec_project: Project):
    (spec_project.root / "specs/changes/archive/2026-01-01-arch-test-examples").mkdir(parents=True)
    res = spec_project.maikit("spec", "new", "examples")
    assert res.code == 0, res.output
    dup = spec_project.maikit("spec", "new", "arch-test-examples")
    assert dup.code == 1 and "already exists" in dup.stderr


def _ready_change(p: Project, cap: str = "export") -> None:
    p.maikit("spec", "new", "add-export")
    p.write(
        "specs/changes/add-export/spec.md",
        f"""
        # Spec delta: add-export

        Capability: {cap}

        ## ADDED Requirements

        ### Requirement: CSV export

        #### Scenario: export orders
        - GIVEN orders
        - WHEN exported
        - THEN a CSV exists
        """,
    )
    p.write("specs/changes/add-export/tasks.md", "# Tasks\n\n- [x] 1. done\n")


def test_archive_refuses_open_tasks(spec_project: Project):
    _ready_change(spec_project)
    spec_project.write("specs/changes/add-export/tasks.md", "- [x] a\n- [ ] write the docs\n")
    spec_project.write("specs/current/export/spec.md", "Changes: add-export\n")
    res = spec_project.maikit("spec", "archive", "add-export")
    assert res.code == 1
    assert "open task: write the docs" in res.stderr
    assert "mark it [x]" in res.stderr


def test_archive_requires_current_spec_to_name_change(spec_project: Project):
    _ready_change(spec_project)
    res = spec_project.maikit("spec", "archive", "add-export")
    assert res.code == 1 and "specs/current/export/spec.md" in res.stderr
    spec_project.write("specs/current/export/spec.md", "# Export\n\nChanges: other-change\n")
    res = spec_project.maikit("spec", "archive", "add-export")
    assert res.code == 1 and "does not mention change 'add-export'" in res.stderr


def test_archive_requires_capability_and_scenario(spec_project: Project):
    spec_project.maikit("spec", "new", "add-export")
    spec_project.write("specs/changes/add-export/tasks.md", "- [x] a\n")
    spec_project.write("specs/changes/add-export/spec.md", "Capability: <capability-name>\n")
    res = spec_project.maikit("spec", "archive", "add-export")
    assert res.code == 1
    assert "Scenario" in res.stderr and "Capability" in res.stderr


def test_archive_moves_finished_change(spec_project: Project):
    _ready_change(spec_project)
    spec_project.write("specs/current/export/spec.md", "# Export\n\n## Changes\n- add-export\n")
    res = spec_project.maikit("spec", "archive", "add-export")
    assert res.code == 0, res.output
    assert not (spec_project.root / "specs/changes/add-export").exists()
    assert (spec_project.root / "specs/changes/archive/2026-12-05-add-export/spec.md").is_file()


def test_generated_files_use_lf_line_endings(spec_project: Project):
    spec_project.maikit("spec", "new", "add-export")
    for name in ("proposal.md", "spec.md", "tasks.md"):
        assert b"\r" not in (spec_project.root / "specs/changes/add-export" / name).read_bytes()
