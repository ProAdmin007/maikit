"""Scenarios from the arch-test-examples change (Python and TypeScript run locally;
Java, .NET and Go run in the framework's CI workflow)."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import BASH, REPO

pytestmark = pytest.mark.slow
ARCH = REPO / "arch-tests"
LINT_IMPORTS = shutil.which("lint-imports", path=str(Path(sys.executable).parent)) or shutil.which("lint-imports")


def run(command: str, cwd: Path, env_extra: str = "") -> subprocess.CompletedProcess:
    return subprocess.run(
        [BASH, "-c", f"{env_extra}{command}"],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


@pytest.mark.skipif(LINT_IMPORTS is None, reason="import-linter missing")
def test_python_contracts_pass_and_catch_a_violation(tmp_path: Path):
    work = tmp_path / "python"
    shutil.copytree(ARCH / "python", work)
    cmd = f"'{Path(LINT_IMPORTS).as_posix()}' --no-cache"
    ok = run(cmd, work, "PYTHONPATH=src ")
    assert ok.returncode == 0, ok.stdout + ok.stderr
    order = work / "src/shop/domain/order.py"
    order.write_text(order.read_text() + "\nfrom shop.infrastructure.repository import InMemoryOrderRepository\n")
    bad = run(cmd, work, "PYTHONPATH=src ")
    assert bad.returncode != 0
    assert "Domain must not import infrastructure (fix:" in bad.stdout
    assert "shop.domain.order -> shop.infrastructure.repository" in bad.stdout


DEPCRUISE = ARCH / "typescript" / "node_modules" / ".bin" / "depcruise"


@pytest.mark.skipif(not DEPCRUISE.exists(), reason="run npm install in arch-tests/typescript")
def test_typescript_rules_pass_and_catch_a_violation(tmp_path: Path):
    work = tmp_path / "ts"
    shutil.copytree(ARCH / "typescript", work, ignore=shutil.ignore_patterns("node_modules"))
    cmd = f"{DEPCRUISE.as_posix()} src --config .dependency-cruiser.cjs --output-type err-long"
    ok = run(cmd, work)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    order = work / "src/domain/order.ts"
    order.write_text(
        order.read_text()
        + 'import { InMemoryOrderRepository } from "../infrastructure/inMemoryOrderRepository.ts";\n'
        + "export const leak = InMemoryOrderRepository;\n"
    )
    bad = run(cmd, work)
    assert bad.returncode != 0
    assert "domain-is-independent" in bad.stdout
    assert "Fix: define an interface in src/domain" in bad.stdout
