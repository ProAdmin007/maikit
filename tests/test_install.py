"""Scenarios from the installer change."""

import os
from pathlib import Path

import pytest

from conftest import REPO, run_bash

pytestmark = pytest.mark.slow


def install(target: Path, *args: str):
    return run_bash(REPO / "install.sh", "--target", target.as_posix(), *args, cwd=target.parent)


def snapshot(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


@pytest.fixture
def py_target(tmp_path: Path) -> Path:
    target = tmp_path / "parent" / "service"
    target.mkdir(parents=True)
    (target / "pyproject.toml").write_text('[project]\nname = "service"\n')
    (tmp_path / "parent" / "sibling.txt").write_text("do not touch\n")
    return target


def test_dry_run_writes_nothing(py_target: Path):
    before = snapshot(py_target.parent)
    res = install(py_target, "--dry-run")
    assert res.code == 0, res.output
    assert "create     AGENTS.md" in res.stdout
    assert "dry run: nothing was written" in res.stdout
    assert snapshot(py_target.parent) == before


def test_python_install_detects_language_and_passes_its_own_checks(py_target: Path):
    res = install(py_target)
    assert res.code == 0, res.output
    assert "languages: python" in res.stdout
    agents = (py_target / "AGENTS.md").read_text()
    assert "- Lint: `ruff check .`" in agents
    assert "Architecture tests" not in agents, "empty commands are left out"
    config = (py_target / ".maikit/config.toml").read_text()
    assert 'lint = "ruff check ."' in config and 'pattern = "*.py"' in config
    assert (py_target / ".maikit/arch-tests/python/.importlinter").is_file()
    assert not (py_target / ".maikit/arch-tests/typescript").exists()
    adr = (py_target / "docs/adr/0001-adopt-maikit.md").read_text()
    assert adr.startswith("# ADR-0001: Adopt maikit") and "2026-12-05" in adr
    assert (py_target / "CLAUDE.md").read_text().startswith("@AGENTS.md")
    for check in ("check-agents-md.sh", "check-adr.sh", "check-error-masking.sh"):
        result = run_bash(py_target / ".maikit/scripts" / check, cwd=py_target)
        assert result.code == 0, (check, result.output)


def test_second_run_changes_nothing(py_target: Path):
    install(py_target)
    before = snapshot(py_target)
    res = install(py_target)
    assert res.code == 0, res.output
    assert "Done: 0 created" in res.stdout
    assert "0 overwritten, 0 conflict(s)" in res.stdout
    assert snapshot(py_target) == before


def test_changed_file_is_kept_and_kit_version_goes_to_kit_new(py_target: Path):
    install(py_target)
    agents = py_target / "AGENTS.md"
    agents.write_text(agents.read_text() + "- Team rule: no ORM in handlers.\n")
    res = install(py_target)
    assert "conflict   AGENTS.md" in res.stdout
    assert "Team rule" in agents.read_text()
    assert (py_target / "AGENTS.md.kit-new").is_file()
    again = install(py_target)
    assert "kept       AGENTS.md" in again.stdout
    assert "0 conflict(s)" in again.stdout


def test_force_overwrites(py_target: Path):
    install(py_target)
    agents = py_target / "AGENTS.md"
    agents.write_text("# mine\n")
    res = install(py_target, "--force")
    assert "overwrite  AGENTS.md" in res.stdout
    assert agents.read_text().startswith("# AGENTS.md")


def test_tool_selection(py_target: Path):
    res = install(py_target, "--tools", "codex,cursor")
    assert res.code == 0, res.output
    assert not (py_target / "CLAUDE.md").exists()
    assert not (py_target / ".claude").exists()
    assert (py_target / ".cursor/rules/maikit.mdc").is_file()
    assert not (py_target / ".github/copilot-instructions.md").exists()
    assert (py_target / "AGENTS.md").is_file()


def test_typescript_detection_uses_project_tools(tmp_path: Path):
    target = tmp_path / "app"
    target.mkdir()
    (target / "package.json").write_text(
        '{"scripts": {"test": "node --test"}, "devDependencies": {"prettier": "3.10.2", "typescript": "6.0.3"}}\n'
    )
    (target / "package-lock.json").write_text("{}\n")
    (target / "tsconfig.json").write_text("{}\n")
    (target / ".dependency-cruiser.cjs").write_text("module.exports = {};\n")
    res = install(target)
    assert res.code == 0, res.output
    config = (target / ".maikit/config.toml").read_text()
    assert 'setup = "npm ci"' in config
    assert 'format = "npx --no-install prettier --write ."' in config
    assert 'lint = "npx --no-install tsc --noEmit"' in config
    assert 'test = "npm test"' in config
    assert "depcruise src --config .dependency-cruiser.cjs --output-type err-long" in config
    assert (target / ".maikit/arch-tests/typescript/.dependency-cruiser.cjs").is_file()


def test_lang_override_and_multi_language(py_target: Path):
    res = install(py_target, "--lang", "python,go")
    assert res.code == 0, res.output
    config = (py_target / ".maikit/config.toml").read_text()
    assert 'lint = "ruff check . && go vet ./..."' in config
    assert (py_target / ".maikit/arch-tests/go/arch-go.yml").is_file()


def test_adopt_adr_takes_next_free_number_and_is_never_rewritten(py_target: Path):
    adr = py_target / "docs/adr"
    adr.mkdir(parents=True)
    (adr / "0001-use-postgres.md").write_text("# ADR-0001: Use Postgres\n\n- Status: accepted\n- Date: 2025-01-01\n")
    install(py_target)
    created = adr / "0002-adopt-maikit.md"
    assert created.read_text().startswith("# ADR-0002: Adopt maikit")
    created.write_text(created.read_text().replace("Status: proposed", "Status: accepted"))
    res = install(py_target)
    assert "decision records are never rewritten" in res.stdout
    assert "Status: accepted" in created.read_text()


def test_nothing_is_written_outside_the_target(py_target: Path):
    outside_before = {k: v for k, v in snapshot(py_target.parent).items() if not k.startswith("service/")}
    install(py_target)
    outside_after = {k: v for k, v in snapshot(py_target.parent).items() if not k.startswith("service/")}
    assert outside_after == outside_before


@pytest.mark.skipif(os.name == "nt", reason="symlinks need extra privileges on Windows")
def test_symlink_pointing_outside_is_refused(py_target: Path, tmp_path: Path):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (py_target / "docs").symlink_to(elsewhere, target_is_directory=True)
    res = install(py_target)
    assert res.code == 2
    assert "refusing to write outside the target" in res.stderr
    assert not any(elsewhere.iterdir())


def test_bad_arguments_and_targets(py_target: Path, tmp_path: Path):
    res = install(tmp_path / "missing")
    assert res.code == 2 and "does not exist" in res.stderr and "Fix:" in res.stderr
    res = install(py_target, "--tools", "emacs")
    assert res.code == 2 and "unknown tool 'emacs'" in res.stderr
    res = run_bash(REPO / "install.sh", "--target", REPO.as_posix(), cwd=REPO)
    assert res.code == 2 and "its own source tree" in res.stderr
