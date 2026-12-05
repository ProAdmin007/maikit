"""Scenarios from the installer-upgrade change."""

from pathlib import Path

import pytest

from conftest import REPO, run_bash

pytestmark = pytest.mark.slow


def install(target: Path, *args: str):
    return run_bash(REPO / "install.sh", "--target", target.as_posix(), *args, cwd=target.parent)


@pytest.fixture
def installed(tmp_path: Path) -> Path:
    target = tmp_path / "service"
    target.mkdir()
    (target / "pyproject.toml").write_text('[project]\nname = "service"\n')
    assert install(target).code == 0
    return target


def snapshot(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_upgrade_updates_kit_files_and_leaves_team_files_alone(installed: Path):
    script = installed / ".maikit/scripts/lib/maikit/core.py"
    script.write_text("# outdated copy\n")
    stale = installed / ".maikit/scripts/lib/maikit/removed_in_new_version.py"
    stale.write_text("x = 1\n")
    agents = installed / "AGENTS.md"
    agents.write_text(agents.read_text() + "- Team rule.\n")
    config = installed / ".maikit/config.toml"
    config.write_text(config.read_text().replace("max_percentage = 3.0", "max_percentage = 7.5"))
    (installed / ".maikit/VERSION").write_text("0.0.9\n")

    res = install(installed, "--upgrade")
    assert res.code == 0, res.output
    assert "maikit upgrade 0.0.9 -> " in res.stdout
    assert script.read_text() == (REPO / "scripts/lib/maikit/core.py").read_text()
    assert not stale.exists()
    assert "remove     .maikit/scripts/lib/maikit/removed_in_new_version.py" in res.stdout
    assert "Team rule" in agents.read_text()
    assert "max_percentage = 7.5" in config.read_text()
    assert not list(installed.rglob("*.kit-new"))


def test_upgrade_twice_changes_nothing(installed: Path):
    install(installed, "--upgrade")
    before = snapshot(installed)
    res = install(installed, "--upgrade")
    assert "0 updated, 0 removed" in res.stdout
    assert snapshot(installed) == before


def test_upgrade_dry_run_writes_nothing(installed: Path):
    (installed / ".maikit/scripts/lib/maikit/core.py").write_text("# outdated\n")
    before = snapshot(installed)
    res = install(installed, "--upgrade", "--dry-run")
    assert res.code == 0
    assert "overwrite  .maikit/scripts/lib/maikit/core.py" in res.stdout
    assert snapshot(installed) == before


def test_upgrade_requires_an_installation(tmp_path: Path):
    target = tmp_path / "empty"
    target.mkdir()
    res = install(target, "--upgrade")
    assert res.code == 2
    assert "no maikit installation found" in res.stderr and "Fix:" in res.stderr
