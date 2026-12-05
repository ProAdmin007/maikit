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
