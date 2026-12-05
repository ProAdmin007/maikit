"""`maikit run <name>` and `maikit on-edit <files>`: execute commands from .maikit/config.toml.

Hooks, pre-commit and CI all go through here, so instructions and enforcement use the
same command lines (ADR-0004).
"""

from __future__ import annotations

import argparse
import shlex
import subprocess
from pathlib import Path

from maikit.core import CONFIG_REL, Report, find_bash, find_root, glob_match, is_excluded, load_config, run_shell, tail

NOT_FOUND = 127
BATCH = 100


def relative_to_root(root: Path, name: str) -> str | None:
    path = Path(name)
    if not path.is_absolute():
        path = Path.cwd() / path
    try:
        return path.resolve().relative_to(root).as_posix()
    except ValueError:
        return None


def on_edit_commands(cfg: dict, rel: str) -> list[str]:
    commands = []
    for entry in cfg["on_edit"]:
        if glob_match(rel, entry["pattern"]):
            commands.extend(c.replace("{file}", shlex.quote(rel)) for c in entry["run"])
    return commands


def run_on_edit(root: Path, cfg: dict, rel: str, timeout: float | None) -> list[tuple[str, int, str]]:
    """Run every matching on_edit command for one file; returns (command, exit code, output)."""
    return [(cmd, *run_shell(cmd, cwd=root, timeout=timeout)) for cmd in on_edit_commands(cfg, rel)]


def run_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="maikit run", description=f"Run named commands from {CONFIG_REL}.")
    parser.add_argument("names", nargs="+", help="setup, format, lint, test, test_fast, arch")
    args = parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    report = Report("run")
    for name in args.names:
        if name not in cfg["commands"]:
            report.error(name, "unknown command name.", f"Use one of: {', '.join(cfg['commands'])}.")
            continue
        command = str(cfg["commands"][name]).strip()
        if not command:
            print(f"maikit run {name}: skipped, commands.{name} is empty in {CONFIG_REL}")
            continue
        print(f"maikit run {name}: {command}", flush=True)
        code = subprocess.run([find_bash(), "-c", command], cwd=root).returncode
        if code != 0:
            report.error(
                f"commands.{name}",
                f"`{command}` exited with {code}.",
                f"Fix the problems printed above, then rerun `maikit run {name}`.\n"
                + (
                    "The command was not found: install the project's tools (commands.setup)."
                    if code == NOT_FOUND
                    else f"To change what runs, edit commands.{name} in {CONFIG_REL} and the same line in AGENTS.md."
                ),
            )
    return report.finish(", ".join(args.names))


def on_edit_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="maikit on-edit", description="Run [[on_edit]] commands for files.")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    report = Report("on-edit")
    rels = []
    for name in args.files:
        rel = relative_to_root(root, name)
        if rel is not None and not is_excluded(rel, cfg["exclude"]) and (root / rel).is_file():
            rels.append(rel)
    # Batch files per command template ({file} receives up to BATCH files) to keep
    # `pre-commit run --all-files` fast on large repositories.
    count = 0
    for entry in cfg["on_edit"]:
        matching = [rel for rel in rels if glob_match(rel, entry["pattern"])]
        for start in range(0, len(matching), BATCH):
            chunk = matching[start : start + BATCH]
            quoted = " ".join(shlex.quote(rel) for rel in chunk)
            label = chunk[0] if len(chunk) == 1 else f"{len(chunk)} {entry['pattern']} file(s)"
            for template in entry["run"]:
                command = template.replace("{file}", quoted)
                code, output = run_shell(command, cwd=root)
                count += 1
                if code == NOT_FOUND:
                    report.error(
                        label, f"`{template}`: command not found.", "Install the project's tools (commands.setup)."
                    )
                elif code != 0:
                    report.error(
                        label,
                        f"`{template}` exited with {code}:\n{tail(output, 30)}",
                        "Fix the reported problems and commit again.",
                    )
    return report.finish(f"{count} command run(s)")
