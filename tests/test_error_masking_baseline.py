"""Scenarios from the error-masking-baseline change."""

import json

from conftest import Project

LEGACY = "def legacy(x):\n    try:\n        x()\n    except Exception:\n        pass\n"
NEW = "def fresh(x):\n    try:\n        x()\n    except ValueError:\n        pass\n"


def check(p: Project, *args: str):
    return p.script("check-error-masking.sh", *args)


def test_update_baseline_records_findings_and_then_passes(project: Project):
    project.write("src/legacy.py", LEGACY)
    assert check(project).code == 1
    res = check(project, "--update-baseline")
    assert res.code == 0, res.output
    assert "wrote 1 finding(s) to .maikit/error-masking-baseline.json" in res.stdout
    data = json.loads(project.read(".maikit/error-masking-baseline.json"))
    assert data["findings"][0]["file"] == "src/legacy.py"
    res = check(project)
    assert res.code == 0, res.output
    assert "1 known finding(s)" in res.stdout


def test_new_findings_still_fail(project: Project):
    project.write("src/legacy.py", LEGACY)
    check(project, "--update-baseline")
    project.write("src/fresh.py", NEW)
    res = check(project)
    assert res.code == 1
    assert "src/fresh.py:4" in res.stderr
    assert "src/legacy.py" not in res.stderr


def test_baseline_survives_moved_lines_but_not_extra_copies(project: Project):
    project.write("src/legacy.py", LEGACY)
    check(project, "--update-baseline")
    project.write("src/legacy.py", "import os\n\n\n" + LEGACY)
    assert check(project).code == 0, "line numbers are not part of the fingerprint"
    project.write("src/legacy.py", LEGACY + "\n\n" + LEGACY.replace("def legacy", "def legacy2"))
    res = check(project)
    assert res.code == 1, "a second identical swallow is a new finding"


def test_fixed_findings_are_reported_as_stale(project: Project):
    project.write("src/legacy.py", LEGACY)
    check(project, "--update-baseline")
    project.write("src/legacy.py", "def legacy(x):\n    x()\n")
    res = check(project)
    assert res.code == 0
    assert "run --update-baseline to remove them" in res.stdout


def test_baseline_path_is_configurable_and_broken_file_is_reported(project: Project):
    project.config('[error_masking]\nbaseline = "quality/masking.json"\n')
    project.write("src/legacy.py", LEGACY)
    check(project, "--update-baseline")
    assert (project.root / "quality/masking.json").is_file()
    project.write("quality/masking.json", "{not json")
    res = check(project)
    assert res.code == 1 and "unreadable baseline" in res.stderr
