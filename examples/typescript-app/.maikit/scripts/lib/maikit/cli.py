"""Command dispatch for the `maikit` entry point."""

from __future__ import annotations

import sys

from maikit import __version__, adr, agents_md, commands, duplication, error_masking, hooks, spec_links, specs
from maikit.core import ConfigError

USAGE = """usage: maikit <command> [args]

commands:
  check agents-md                     AGENTS.md length, sections, links, command sync
  check adr                           ADR status, successor links, numbering
  check spec-links <msg-file> | --commits RANGE | --pr-event FILE
                                      require a spec/ADR link or a justified quick path
  check error-masking [files]         empty catch/except blocks and swallowed errors
  check duplication                   duplicated code above the threshold (jscpd)
  adr new "<title>" [--supersedes N]  create a proposed ADR with the next number
  run <name>...                       run commands from .maikit/config.toml (lint, test, arch, ...)
  on-edit <file>...                   run the [[on_edit]] commands for files (pre-commit)
  hook pre-bash|post-edit|stop        Claude Code hooks (read hook JSON on stdin)
  spec new <id> | spec archive <id>   manage spec changes in specs/changes/
  version                             print the maikit version
  help                                show this message
"""

CHECKS = {
    "agents-md": agents_md.main,
    "adr": adr.check,
    "spec-links": spec_links.main,
    "error-masking": error_masking.main,
    "duplication": duplication.main,
}


def _check(argv: list[str]) -> int:
    if not argv or argv[0] not in CHECKS:
        names = ", ".join(sorted(CHECKS))
        print(f"maikit check: name a check.\n  Fix: use one of: {names}.", file=sys.stderr)
        return 2
    return CHECKS[argv[0]](argv[1:])


def _commands():
    return {
        "adr": adr.main,
        "check": _check,
        "hook": hooks.main,
        "on-edit": commands.on_edit_main,
        "run": commands.run_main,
        "spec": specs.main,
    }


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(USAGE)
        return 0
    if argv[0] in ("version", "--version"):
        print(f"maikit {__version__}")
        return 0
    handler = _commands().get(argv[0])
    if handler is None:
        print(f"maikit: unknown command '{argv[0]}'.\n  Fix: run 'maikit help' for the list.", file=sys.stderr)
        return 2
    try:
        return handler(argv[1:])
    except ConfigError as exc:
        print(f"maikit: {exc}", file=sys.stderr)
        return 2
