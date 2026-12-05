"""Definition of done, end to end: both examples pass their checks, and each deliberate
violation (architecture, empty catch, duplication, oversized AGENTS.md) is caught with a fix."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import pytest

from conftest import REPO, Result, run_bash

pytestmark = pytest.mark.slow

EXAMPLES = REPO / "examples"
JSCPD = REPO / "node_modules" / ".bin" / "jscpd"
TS_MODULES = EXAMPLES / "typescript-app" / "node_modules"

VIOLATIONS = {
    "python-service": {
        "arch_file": "src/inventory/domain/stock.py",
        "arch_code": "\nfrom inventory.infrastructure.memory_repository import InMemoryStockRepository  # noqa\n",
        "arch_fix": "Domain must not import infrastructure, see ADR-0002 (fix:",
        "catch_file": "src/inventory/service/sync.py",
        "catch_code": "def sync(push):\n    try:\n        push()\n    except Exception:\n        pass\n",
        "dup_source": "src/inventory/domain/stock.py",
        "dup_copy": "src/inventory/service/stock_copy.py",
    },
    "typescript-app": {
        "arch_file": "src/domain/cart.ts",
        "arch_code": '\nimport { MemoryCartRepository } from "../infrastructure/memoryCartRepository.ts";\n'
        "export const leak = MemoryCartRepository;\n",
        "arch_fix": "Fix: define an interface in src/domain",
        "catch_file": "src/api/sync.ts",
        "catch_code": "export function sync(push: () => void): void {\n  try {\n    push();\n  } catch {}\n}\n",
        "dup_source": "src/domain/cart.ts",
        "dup_copy": "src/api/cartCopy.ts",
    },
}


def _env() -> dict:
    env = {"PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")}
    if JSCPD.exists():
        env["MAIKIT_JSCPD"] = f"'{JSCPD.as_posix()}'"
    return env


@pytest.fixture(params=sorted(VIOLATIONS))
def example(request, tmp_path: Path):
    name = request.param
    if name == "typescript-app" and not TS_MODULES.is_dir():
        pytest.skip("run npm ci in examples/typescript-app")
    work = tmp_path / name
    shutil.copytree(EXAMPLES / name, work, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
    link = work / "node_modules"
    if TS_MODULES.is_dir() and name == "typescript-app":
        if os.name == "nt":
            import _winapi

            _winapi.CreateJunction(str(TS_MODULES), str(link))
        else:
            link.symlink_to(TS_MODULES, target_is_directory=True)
    yield name, work
    if link.exists() or link.is_symlink():
        os.unlink(link) if os.name != "nt" else os.rmdir(link)  # remove the link, never its target


def kit(work: Path, script: str, *args: str) -> Result:
    return run_bash(work / ".maikit/scripts" / script, *args, cwd=work, env=_env())


def test_example_passes_all_checks(example):
    name, work = example
    for script in ("check-agents-md.sh", "check-adr.sh", "check-error-masking.sh", "check-duplication.sh"):
        res = kit(work, script)
        assert res.code == 0, (name, script, res.output)
    res = kit(work, "maikit", "run", "lint", "test", "arch")
    assert res.code == 0, (name, res.output)


def test_reinstall_dry_run_finds_kit_up_to_date(example):
    name, work = example
    res = run_bash(REPO / "install.sh", "--target", work.as_posix(), "--dry-run", cwd=work)
    assert res.code == 0, res.output
    assert "Done: 0 created" in res.stdout
    conflicts = sorted(line.split()[1] for line in res.stdout.splitlines() if line.strip().startswith("conflict"))
    assert conflicts == [".maikit/config.toml", "AGENTS.md"], "only the team's deliberate customizations differ"


def test_architecture_violation_is_caught(example):
    name, work = example
    v = VIOLATIONS[name]
    target = work / v["arch_file"]
    target.write_text(target.read_text() + v["arch_code"])
    res = kit(work, "maikit", "run", "arch")
    assert res.code == 1, res.output
    assert v["arch_fix"] in " ".join(res.output.split())  # tools wrap long lines
    assert "Fix:" in res.output


def test_empty_catch_is_caught(example):
    name, work = example
    v = VIOLATIONS[name]
    (work / v["catch_file"]).write_text(v["catch_code"])
    res = kit(work, "check-error-masking.sh")
    assert res.code == 1, res.output
    assert v["catch_file"] in res.stderr
    assert "Fix: Handle the error" in res.stderr


@pytest.mark.skipif(not JSCPD.exists() and shutil.which("jscpd") is None, reason="jscpd not installed")
def test_duplicated_code_is_caught(example):
    name, work = example
    v = VIOLATIONS[name]
    shutil.copy(work / v["dup_source"], work / v["dup_copy"])
    res = kit(work, "check-duplication.sh")
    assert res.code == 1, res.output
    assert v["dup_copy"] in res.stderr
    assert "Fix: Extract the duplicated logic" in res.stderr


def test_oversized_agents_md_is_caught(example):
    name, work = example
    agents = work / "AGENTS.md"
    agents.write_text(agents.read_text() + "".join(f"- Generic advice number {i}.\n" for i in range(60)))
    res = kit(work, "check-agents-md.sh")
    assert res.code == 1, res.output
    assert "the limit is 80" in res.stderr
    assert "Fix: Shorten it" in res.stderr
