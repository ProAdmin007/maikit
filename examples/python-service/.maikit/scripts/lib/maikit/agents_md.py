"""check-agents-md: AGENTS.md files stay short, specific, linked and in sync (ADR-0004, ADR-0005)."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from urllib.parse import unquote

from maikit.core import CONFIG_REL, Report, find_root, list_files, load_config, read_text

HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
FENCE_RE = re.compile(r"^\s*(```|~~~)")

RESEARCH = "Gloaguen et al. (ICLR 2026) found such content raises cost without improving results."


def _norm(heading: str) -> str:
    heading = heading.replace("&", "and").strip().lower()
    return re.sub(r"[^a-z0-9 ]+", "", heading).strip()


def _prose_lines(text: str):
    """(line number, line) pairs outside fenced code blocks."""
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield number, line


def _check_file(root: Path, rel: str, text: str, is_root: bool, cfg: dict, report: Report) -> None:
    opts = cfg["agents_md"]
    limit = opts["max_lines"] if is_root else opts["nested_max_lines"]
    count = len(text.splitlines())
    if count > limit:
        report.error(
            rel,
            f"{count} lines; the limit is {limit}.",
            "Shorten it: delete what an agent can learn from the code (overviews, structure,\n"
            "style rules the linter already enforces). Keep exact commands, forbidden patterns\n"
            "and links to specs/ADRs. Move package-specific rules into a nested AGENTS.md.",
        )

    headings = {}
    for number, line in _prose_lines(text):
        match = HEADING_RE.match(line)
        if match:
            headings.setdefault(_norm(match.group(1)), number)
        for link in LINK_RE.findall(line):
            _check_link(root, rel, number, link, report)

    if is_root:
        for section in opts["required_sections"]:
            if _norm(section) not in headings:
                report.error(
                    rel,
                    f"required section '## {section}' is missing.",
                    f"Add a '## {section}' heading with the project's specifics "
                    "(see templates/AGENTS.md.tmpl for what belongs there).",
                )
    for section in opts["forbidden_sections"]:
        number = headings.get(_norm(section))
        if number:
            report.error(
                f"{rel}:{number}",
                f"section '{section}' restates what the code already shows.",
                f"Remove the section; agents read the code themselves. {RESEARCH}",
            )

    if is_root:
        for name in opts["sync_commands"]:
            command = str(cfg["commands"].get(name, "")).strip()
            if command and command not in text:
                report.error(
                    rel,
                    f"does not mention commands.{name} = `{command}` from {CONFIG_REL}.",
                    "Add that exact command under '## Commands' (hooks and CI run it),\n"
                    f"or change commands.{name} in {CONFIG_REL} so both say the same.",
                )


def _check_link(root: Path, rel: str, number: int, link: str, report: Report) -> None:
    if link.startswith("#") or SCHEME_RE.match(link):
        return
    target = unquote(link.split("#", 1)[0])
    if not target:
        return
    base = root if target.startswith("/") else (root / rel).parent
    if not (base / target.lstrip("/")).exists():
        report.error(
            f"{rel}:{number}",
            f"dead link to '{link}'.",
            "Correct the path, or remove the link if the document is gone.\n"
            "If it pointed to a superseded ADR, link to the ADR that supersedes it.",
        )


def _check_pointers(root: Path, report: Report) -> None:
    claude = root / "CLAUDE.md"
    if claude.is_file() and not claude.is_symlink():
        text = read_text(claude) or ""
        if not re.search(r"^\s*@(\./)?AGENTS\.md\s*$", text, re.MULTILINE):
            report.error(
                "CLAUDE.md",
                "does not import AGENTS.md.",
                "Put '@AGENTS.md' on its own line in CLAUDE.md and move rules into AGENTS.md,\n"
                "so there is one source of truth for every agent (ADR-0005).",
            )
    copilot = root / ".github" / "copilot-instructions.md"
    if copilot.is_file() and "AGENTS.md" not in (read_text(copilot) or ""):
        report.error(
            ".github/copilot-instructions.md",
            "does not point to AGENTS.md.",
            "Replace its rules with a pointer to AGENTS.md and move the rules there.",
        )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="check-agents-md", description="Check AGENTS.md length, sections, links and command sync."
    )
    parser.add_argument("files", nargs="*", help="ignored; all AGENTS.md files are always checked")
    parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    report = Report("check-agents-md")
    files = [f for f in list_files(root, exclude=cfg["exclude"]) if f.rsplit("/", 1)[-1] == "AGENTS.md"]
    if "AGENTS.md" not in files:
        report.error(
            "AGENTS.md",
            "the repository has no root AGENTS.md.",
            "Create one from templates/AGENTS.md.tmpl (install.sh does this for you).",
        )
    for rel in files:
        text = read_text(root / rel)
        if text is None:
            report.error(rel, "cannot be read as UTF-8.", "Save it as UTF-8.")
            continue
        _check_file(root, rel, text, rel == "AGENTS.md", cfg, report)
    _check_pointers(root, report)
    return report.finish(f"{len(files)} AGENTS.md file(s)")
