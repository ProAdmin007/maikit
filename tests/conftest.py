"""Test helpers: run maikit's bash entry points against throwaway projects."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
TEMPLATES = REPO / "templates"

sys.path.insert(0, str(SCRIPTS / "lib"))
from maikit.core import find_bash  # noqa: E402

BASH = find_bash()


@dataclass
class Result:
    code: int
    stdout: str
    stderr: str

    @property
    def output(self) -> str:
        return self.stdout + self.stderr


def run_bash(script: Path, *args: str, cwd: Path, env: dict | None = None, stdin: str | None = None) -> Result:
    full_env = os.environ.copy()
    full_env.pop("MAIKIT_ROOT", None)
    full_env["MAIKIT_TODAY"] = "2026-12-05"
    full_env.update(env or {})
    proc = subprocess.run(
        [BASH, script.as_posix(), *args],
        cwd=cwd,
        env=full_env,
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    return Result(proc.returncode, proc.stdout, proc.stderr)


class Project:
    """A temporary target repository."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def write(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8", newline="\n")
        return path

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def config(self, toml: str = "") -> None:
        self.write(".maikit/config.toml", toml)

    def git(self, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args], cwd=self.root, capture_output=True, text=True, check=True, encoding="utf-8"
        )
        return proc.stdout

    def git_init(self) -> None:
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "maikit test")
        self.git("config", "commit.gpgsign", "false")

    def commit_all(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--no-verify", "-m", message)

    def maikit(self, *args: str, **kw) -> Result:
        return run_bash(SCRIPTS / "maikit", *args, cwd=self.root, **kw)

    def script(self, name: str, *args: str, **kw) -> Result:
        return run_bash(SCRIPTS / name, *args, cwd=self.root, **kw)


@pytest.fixture
def project(tmp_path: Path) -> Project:
    root = tmp_path / "repo"
    root.mkdir()
    proj = Project(root)
    proj.config("")
    return proj


@pytest.fixture
def spec_project(project: Project) -> Project:
    shutil.copytree(TEMPLATES / "specs" / "changes" / "_template", project.root / "specs/changes/_template")
    return project
