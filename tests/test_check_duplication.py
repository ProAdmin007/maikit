"""Scenarios from the check-duplication change."""

import shutil

import pytest

from conftest import REPO, Project

LOCAL_JSCPD = REPO / "node_modules" / ".bin" / "jscpd"
pytestmark = pytest.mark.skipif(
    not LOCAL_JSCPD.exists() and shutil.which("jscpd") is None, reason="jscpd not installed (run npm ci)"
)

BLOCK = """
export function computeTotal(items) {
  let total = 0;
  for (const item of items) {
    if (item.price > 10) {
      total += item.price * item.quantity;
    } else {
      total += item.price + item.shipping;
    }
  }
  return Math.round(total * 1.21 * 100) / 100;
}
"""


def unique(n: int) -> str:
    return "".join(f"export const value{n}_{i} = {i} * {n};\n" for i in range(40))


def test_low_duplication_passes(project: Project):
    project.write("src/a.js", BLOCK + unique(1))
    project.write("src/b.js", unique(2))
    res = project.script("check-duplication.sh")
    assert res.code == 0, res.output
    assert "limit 3.0%" in res.stdout


def test_duplication_above_threshold_fails_with_locations(project: Project):
    project.write("src/a.js", BLOCK + unique(1))
    project.write("src/b.js", BLOCK.replace("computeTotal", "computeTotal") + unique(2))
    res = project.script("check-duplication.sh")
    assert res.code == 1, res.output
    assert "the limit is 3.0%" in res.stderr
    assert "src/a.js:" in res.stderr and "src/b.js:" in res.stderr
    assert "Fix: Extract the duplicated logic" in res.stderr


def test_threshold_paths_and_ignore_are_configurable(project: Project):
    project.write("src/a.js", BLOCK + unique(1))
    project.write("generated/b.js", BLOCK + unique(2))
    project.config('[duplication]\nignore = ["generated/**"]\n')
    assert project.script("check-duplication.sh").code == 0
    project.config("[duplication]\nmax_percentage = 50.0\n")
    assert project.script("check-duplication.sh").code == 0
    project.config('[duplication]\npaths = ["src"]\n')
    assert project.script("check-duplication.sh").code == 0


def test_duplicated_documentation_does_not_count(project: Project):
    project.write("src/a.js", unique(1))
    fenced = "```js\n" + BLOCK + "```\n"
    project.write("docs/a.md", fenced)
    project.write("docs/b.md", fenced)
    assert project.script("check-duplication.sh").code == 0


def test_broken_jscpd_command_explains_install(project: Project):
    project.write("src/a.js", BLOCK)
    res = project.script("check-duplication.sh", env={"MAIKIT_JSCPD": "definitely-not-jscpd"})
    assert res.code == 1
    assert "jscpd@5.4.3" in res.stderr


@pytest.mark.skipif(shutil.which("jscpd") is not None, reason="jscpd is on PATH, cannot simulate its absence")
def test_missing_jscpd_skips_locally_but_fails_in_ci(tmp_path):
    from conftest import SCRIPTS, run_bash

    root = tmp_path / "proj"
    shutil.copytree(SCRIPTS, root / ".maikit" / "scripts")  # no node_modules anywhere near it
    (root / ".maikit" / "config.toml").write_text("")
    (root / "a.js").write_text(BLOCK)
    script = root / ".maikit" / "scripts" / "check-duplication.sh"
    local = run_bash(script, cwd=root, env={"CI": "", "MAIKIT_REQUIRE_JSCPD": "", "MAIKIT_JSCPD": ""})
    assert local.code == 0, local.output
    assert "SKIPPED locally" in local.stderr and "CI still enforces" in local.stderr
    ci = run_bash(script, cwd=root, env={"CI": "true", "MAIKIT_JSCPD": ""})
    assert ci.code == 1 and "jscpd@5.4.3" in ci.stderr
