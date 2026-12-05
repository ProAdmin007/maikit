"""Shared building blocks: configuration, file discovery, reporting and shell execution.

Standard library only (ADR-0003). Check modules depend on this module, never the
other way around (enforced by import-linter, see .importlinter).
"""

from __future__ import annotations

import copy
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

CONFIG_REL = ".maikit/config.toml"

DEFAULT_EXCLUDE = [
    ".git/**",
    "node_modules/**",
    ".venv/**",
    "venv/**",
    "__pycache__/**",
    "dist/**",
    "build/**",
    "target/**",
    "vendor/**",
    "bin/**",
    "obj/**",
    "coverage/**",
    ".maikit/**",
    "*.kit-new",
    "*.min.js",
]

DEFAULTS: dict = {
    "commands": {
        "setup": "",
        "format": "",
        "lint": "",
        "test": "",
        "test_fast": "",
        "arch": "",
    },
    "on_edit": [],
    "exclude": DEFAULT_EXCLUDE,
    "agents_md": {
        "max_lines": 80,
        "nested_max_lines": 80,
        "required_sections": ["Commands", "Forbidden patterns", "Specs and decisions"],
        "forbidden_sections": [
            "Overview",
            "Project overview",
            "Project structure",
            "Directory structure",
            "Repository structure",
            "Folder structure",
            "Tech stack",
        ],
        "sync_commands": ["format", "lint", "test", "arch"],
    },
    "adr": {
        "dir": "docs/adr",
        "template": "docs/adr/0000-template.md",
        "statuses": ["proposed", "accepted", "superseded", "deprecated"],
        "reference_files": ["AGENTS.md", "specs/constitution.md", "specs/current"],
    },
    "specs": {
        "dir": "specs",
        "template_dir": "specs/changes/_template",
    },
    "spec_links": {
        "exempt_types": ["docs", "chore", "ci", "style", "test", "build"],
        "quick_path_max_lines": 100,
    },
    "duplication": {
        "paths": ["."],
        "ignore": [],
        "max_percentage": 3.0,
        # Code only: duplicated docs or data files are not the maintenance problem being measured.
        "formats": [
            "python",
            "javascript",
            "typescript",
            "jsx",
            "tsx",
            "java",
            "csharp",
            "go",
            "kotlin",
            "scala",
            "php",
            "ruby",
            "rust",
            "swift",
            "c",
            "cpp",
            "dart",
            "vue",
            "svelte",
            "bash",
        ],
        "min_tokens": 50,
        "min_lines": 5,
    },
    "error_masking": {
        "paths": ["."],
        "exclude": [],
        "baseline": ".maikit/error-masking-baseline.json",
    },
    "hooks": {
        "protected_branches": ["main", "master"],
        "stop_timeout_seconds": 300,
        "on_edit_timeout_seconds": 120,
    },
}


class ConfigError(Exception):
    """Invalid or unreadable configuration. The message includes a fix."""


# --------------------------------------------------------------------------- config


def find_root(start: str | os.PathLike | None = None) -> Path:
    """Nearest ancestor with .maikit/config.toml, else the git top level, else start."""
    env = os.environ.get("MAIKIT_ROOT")
    if env:
        return Path(env).resolve()
    cur = Path(start or os.getcwd()).resolve()
    for candidate in (cur, *cur.parents):
        if (candidate / CONFIG_REL).is_file():
            return candidate
    top = git(cur, "rev-parse", "--show-toplevel")
    if top is not None and top.strip():
        return Path(top.strip()).resolve()
    return cur


def load_config(root: Path) -> dict:
    """Defaults merged with .maikit/config.toml. Unknown keys are errors, not silence."""
    cfg = copy.deepcopy(DEFAULTS)
    path = root / CONFIG_REL
    if not path.is_file():
        return cfg
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(
            f"{CONFIG_REL}: invalid TOML ({exc}).\n"
            f"Fix: correct the syntax in {CONFIG_REL}; see templates/maikit/config.toml.tmpl."
        ) from exc
    for key, value in data.items():
        if key not in DEFAULTS:
            raise ConfigError(
                f"{CONFIG_REL}: unknown section [{key}].\nFix: remove it or use one of: {', '.join(sorted(DEFAULTS))}."
            )
        default = DEFAULTS[key]
        if isinstance(default, dict):
            if not isinstance(value, dict):
                raise ConfigError(f"{CONFIG_REL}: [{key}] must be a table.\nFix: write it as [{key}].")
            for sub in value:
                if sub not in default:
                    raise ConfigError(
                        f"{CONFIG_REL}: unknown key '{sub}' in [{key}].\nFix: use one of: {', '.join(sorted(default))}."
                    )
            cfg[key].update(value)
        elif key == "exclude":
            if not (isinstance(value, list) and all(isinstance(v, str) for v in value)):
                raise ConfigError(f'{CONFIG_REL}: exclude must be a list of globs.\nFix: exclude = ["generated/**"].')
            cfg[key] = DEFAULT_EXCLUDE + value  # additive: defaults always apply
        else:
            cfg[key] = value
    for i, entry in enumerate(cfg["on_edit"]):
        ok = (
            isinstance(entry, dict)
            and isinstance(entry.get("pattern"), str)
            and isinstance(entry.get("run"), list)
            and all(isinstance(c, str) for c in entry["run"])
        )
        if not ok:
            raise ConfigError(
                f"{CONFIG_REL}: [[on_edit]] entry {i + 1} is invalid.\n"
                'Fix: each entry needs pattern = "*.py" and run = ["tool {file}", ...].'
            )
    return cfg


# --------------------------------------------------------------------------- files


def _glob_regex(pattern: str) -> re.Pattern[str]:
    out, i = "", 0
    anchored = pattern.startswith("/")
    if anchored:
        pattern = pattern[1:]
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
            continue
        if pattern.startswith("**", i):
            out += ".*"
            i += 2
            continue
        ch = pattern[i]
        if ch == "*":
            out += "[^/]*"
        elif ch == "?":
            out += "[^/]"
        elif ch == "{" and "}" in pattern[i:]:
            end = pattern.index("}", i)
            out += "(?:" + "|".join(re.escape(p) for p in pattern[i + 1 : end].split(",")) + ")"
            i = end + 1
            continue
        else:
            out += re.escape(ch)
        i += 1
    if "/" in pattern and not anchored:
        out = "(?:.*/)?" + out
    return re.compile(out + r"\Z")


_GLOB_CACHE: dict[str, re.Pattern[str]] = {}


def glob_match(path: str, pattern: str) -> bool:
    """Match a posix relative path. Patterns without '/' match the file name."""
    rx = _GLOB_CACHE.get(pattern)
    if rx is None:
        rx = _GLOB_CACHE[pattern] = _glob_regex(pattern)
    target = path if "/" in pattern else path.rsplit("/", 1)[-1]
    return rx.match(target) is not None


def is_excluded(path: str, patterns: list[str]) -> bool:
    return any(glob_match(path, p) for p in patterns)


def _under(path: str, prefixes: list[str]) -> bool:
    for prefix in prefixes:
        prefix = prefix.strip().rstrip("/")
        if prefix in ("", "."):
            return True
        if path == prefix or path.startswith(prefix + "/"):
            return True
    return False


def list_files(root: Path, paths: list[str] | None = None, exclude: list[str] | None = None) -> list[str]:
    """Posix paths relative to root: tracked and untracked-but-not-ignored files."""
    paths = paths or ["."]
    exclude = list(exclude or [])
    listed = git(root, "ls-files", "-co", "--exclude-standard", "-z")
    if listed is not None:
        candidates = [p for p in listed.split("\0") if p]
    else:
        candidates = []
        for dirpath, dirnames, filenames in os.walk(root):
            rel_dir = Path(dirpath).relative_to(root).as_posix()
            rel_dir = "" if rel_dir == "." else rel_dir + "/"
            dirnames[:] = [d for d in dirnames if not is_excluded(f"{rel_dir}{d}/x", exclude)]
            candidates.extend(rel_dir + f for f in filenames)
    result = []
    for rel in sorted(set(candidates)):
        if _under(rel, paths) and not is_excluded(rel, exclude) and (root / rel).is_file():
            result.append(rel)
    return result


def archived_changes(archive: Path, change_id: str) -> list[Path]:
    """Archive folders named <YYYY-MM-DD>-<change_id> exactly (not ids that merely end the same)."""
    if not archive.is_dir():
        return []
    pattern = re.compile(r"\d{4}-\d{2}-\d{2}-" + re.escape(change_id))
    return sorted(p for p in archive.iterdir() if p.is_dir() and pattern.fullmatch(p.name))


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


# --------------------------------------------------------------------------- processes


def git(cwd: Path, *args: str) -> str | None:
    """Run git and return stdout, or None when git is missing or the command fails."""
    exe = shutil.which("git")
    if exe is None:
        return None
    proc = subprocess.run([exe, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.stdout if proc.returncode == 0 else None


def find_bash() -> str:
    """A POSIX bash. On Windows, skip the WSL and Store launchers in System32/WindowsApps."""
    env = os.environ.get("MAIKIT_SHELL")
    if env:
        return env
    if os.name != "nt":
        return shutil.which("bash") or "/bin/bash"
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        low = directory.lower()
        if "system32" in low or "windowsapps" in low:
            continue
        candidate = Path(directory) / "bash.exe"
        if candidate.is_file():
            return str(candidate)
    for guess in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe"):
        if Path(guess).is_file():
            return guess
    return "bash"


def run_shell(command: str, cwd: Path, timeout: float | None = None) -> tuple[int, str]:
    """Run a command line with bash; return (exit code, combined output). 124 = timeout."""
    try:
        proc = subprocess.run(
            [find_bash(), "-c", command],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        return 124, out + f"\n(timed out after {timeout:.0f}s)"
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def tail(text: str, lines: int = 40) -> str:
    parts = text.rstrip().splitlines()
    if len(parts) <= lines:
        return "\n".join(parts)
    return "\n".join([f"... ({len(parts) - lines} earlier lines omitted)", *parts[-lines:]])


# --------------------------------------------------------------------------- reporting


class Report:
    """Collects problems; every problem carries a location, a description and a fix."""

    def __init__(self, check: str) -> None:
        self.check = check
        self.problems: list[tuple[str, str, str]] = []

    def error(self, location: str, problem: str, fix: str) -> None:
        self.problems.append((location, problem, fix))

    def finish(self, ok_message: str = "") -> int:
        if not self.problems:
            suffix = f" ({ok_message})" if ok_message else ""
            print(f"maikit {self.check}: OK{suffix}")
            return 0
        out = sys.stderr
        print(f"maikit {self.check}: {len(self.problems)} problem(s) found", file=out)
        for location, problem, fix in self.problems:
            print(f"\nERROR {location}: {problem}", file=out)
            for i, line in enumerate(fix.splitlines()):
                print(("  Fix: " if i == 0 else "       ") + line, file=out)
        return 1


def today() -> str:
    from datetime import date

    return os.environ.get("MAIKIT_TODAY") or date.today().isoformat()
