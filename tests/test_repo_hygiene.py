"""Repository hygiene that Windows checkouts can silently break."""

import subprocess

from conftest import REPO


def test_entry_points_are_executable_in_git():
    out = subprocess.run(["git", "ls-files", "-s"], cwd=REPO, capture_output=True, text=True, check=True).stdout
    wrong = []
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        if path.endswith(".sh") or path.endswith("scripts/maikit"):
            if not meta.startswith("100755"):
                wrong.append(path)
    assert not wrong, f"not executable in git (fix: git update-index --chmod=+x <file>): {wrong}"
