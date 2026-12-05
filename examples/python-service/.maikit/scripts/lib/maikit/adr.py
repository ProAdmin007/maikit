"""check-adr and `maikit adr new`: valid status, live successor links, gap-free numbering."""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from maikit.core import Report, find_root, load_config, read_text, today

FILE_RE = re.compile(r"^(\d{4})-([a-z0-9][a-z0-9-]*)\.md$")
TITLE_RE = re.compile(r"^#\s+(?:ADR[- ]?)?(\d{1,4})\s*[:.]\s*(.+?)\s*$", re.IGNORECASE)
FIELD_RE = re.compile(
    r"^\s*[-*]?\s*\**\s*(status|date|superseded by|supersedes)\s*\**\s*:\s*\**\s*(.*?)\s*$", re.IGNORECASE
)
REF_RE = re.compile(r"ADR[- ]?(\d{1,4})", re.IGNORECASE)
NUM_RE = re.compile(r"(\d{1,4})")
SKIP_NAMES = {"readme.md", "index.md"}
NEW_ADR_FIX = (
    'Create new ADRs with `maikit adr new "<title>"`. Never delete or renumber an ADR;\n'
    "mark it deprecated or superseded instead."
)


@dataclass
class Adr:
    number: int
    rel: str
    status: str = ""
    raw_status: str = ""
    date: str = ""
    superseded_by: int | None = None
    supersedes: list[int] = field(default_factory=list)


def _fields(text: str) -> dict[str, str]:
    """Header fields from YAML front matter (MADR) or '- Key: value' lines before the first '## '."""
    found: dict[str, str] = {}
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            key, _, value = line.partition(":")
            found.setdefault(key.strip().lower().replace("-", " ").replace("_", " "), value.strip().strip("\"'"))
    for line in lines:
        if line.startswith("## "):
            break
        match = FIELD_RE.match(line)
        if match:
            found.setdefault(match.group(1).lower(), match.group(2))
    return found


def _fmt(number: int) -> str:
    return f"ADR-{number:04d}"


def _parse(rel: str, number: int, text: str, statuses: list[str], report: Report) -> Adr:
    adr = Adr(number=number, rel=rel)
    title = next((line for line in text.splitlines() if line.startswith("# ")), "")
    match = TITLE_RE.match(title)
    if not match:
        report.error(
            rel, "first heading is not '# ADR-NNNN: Title'.", f"Start the file with '# {_fmt(number)}: <title>'."
        )
    elif int(match.group(1)) != number:
        report.error(
            rel,
            f"heading says {_fmt(int(match.group(1)))} but the file name says {_fmt(number)}.",
            "Make the heading number match the file name.",
        )
    fields = _fields(text)
    raw = fields.get("status", "").strip()
    adr.raw_status = raw
    inline = re.match(r"superseded\s+by\s+(?:ADR[- ]?)?(\d{1,4})", raw, re.IGNORECASE)
    adr.status = "superseded" if inline else (raw.split()[0].lower().strip(".,") if raw else "")
    if not raw:
        report.error(
            rel,
            "has no status.",
            f"Add '- Status: <status>' below the title; valid statuses: {', '.join(statuses)}.",
        )
    elif adr.status not in statuses:
        report.error(rel, f"invalid status '{raw}'.", f"Use one of: {', '.join(statuses)}.")
    successor = fields.get("superseded by", "")
    if inline:
        successor = successor or inline.group(1)
    num = NUM_RE.search(successor) if successor else None
    adr.superseded_by = int(num.group(1)) if num else None
    adr.supersedes = [int(n) for n in NUM_RE.findall(fields.get("supersedes", ""))]
    adr.date = fields.get("date", "")
    try:
        date.fromisoformat(adr.date)
    except ValueError:
        report.error(rel, f"missing or invalid date '{adr.date}'.", "Add '- Date: YYYY-MM-DD' (the decision date).")
    return adr


def _collect(root: Path, adr_rel: str, statuses: list[str], report: Report) -> dict[int, Adr]:
    adrs: dict[int, Adr] = {}
    adr_dir = root / adr_rel
    if not adr_dir.is_dir():
        return adrs
    for path in sorted(adr_dir.glob("*.md")):
        rel = f"{adr_rel}/{path.name}"
        if path.name.lower() in SKIP_NAMES:
            continue
        match = FILE_RE.match(path.name)
        if not match:
            report.error(rel, "file name is not 'NNNN-kebab-case-title.md'.", "Rename it, e.g. 0007-use-postgres.md.")
            continue
        number = int(match.group(1))
        if number == 0:  # the template
            continue
        text = read_text(path)
        if text is None:
            report.error(rel, "cannot be read as UTF-8.", "Save it as UTF-8.")
            continue
        if number in adrs:
            report.error(rel, f"duplicate number: {adrs[number].rel} already uses {_fmt(number)}.", NEW_ADR_FIX)
            continue
        adrs[number] = _parse(rel, number, text, statuses, report)
    return adrs


def _check_links(adrs: dict[int, Adr], report: Report) -> None:
    for adr in adrs.values():
        if adr.status == "superseded":
            nxt = adr.superseded_by
            if nxt is None:
                report.error(
                    adr.rel,
                    "status is superseded but there is no 'Superseded by: ADR-NNNN'.",
                    "Add '- Superseded by: ADR-NNNN' pointing to the ADR that replaces it,\n"
                    "so agents follow the current decision instead of this one.",
                )
            elif nxt not in adrs:
                report.error(adr.rel, f"'Superseded by' points to {_fmt(nxt)}, which does not exist.", NEW_ADR_FIX)
            else:
                succ = adrs[nxt]
                if succ.status not in ("accepted", "superseded"):
                    report.error(
                        adr.rel,
                        f"is superseded by {_fmt(nxt)}, whose status is '{succ.status}'.",
                        f"Only supersede with an accepted ADR: accept {_fmt(nxt)} first, or set this one\n"
                        "back to accepted until the successor is accepted.",
                    )
                if adr.number not in succ.supersedes:
                    report.error(
                        succ.rel,
                        f"does not list {_fmt(adr.number)} under 'Supersedes'.",
                        f"Add '- Supersedes: {_fmt(adr.number)}' to {succ.rel}.",
                    )
            seen, cur = {adr.number}, adr.superseded_by
            while cur in adrs and adrs[cur].status == "superseded" and adrs[cur].superseded_by:
                if cur in seen:
                    report.error(adr.rel, "the 'Superseded by' chain loops.", "Point the chain to one accepted ADR.")
                    break
                seen.add(cur)
                cur = adrs[cur].superseded_by
        elif adr.superseded_by is not None:
            report.error(
                adr.rel,
                f"has 'Superseded by' but its status is '{adr.status}'.",
                "Set '- Status: superseded', or remove the 'Superseded by' line.",
            )
        if adr.status == "accepted":
            for old in adr.supersedes:
                if old in adrs and adrs[old].status != "superseded":
                    report.error(
                        adrs[old].rel,
                        f"is superseded by accepted {_fmt(adr.number)} but its status is '{adrs[old].status}'.",
                        f"Set '- Status: superseded' and add '- Superseded by: {_fmt(adr.number)}'.",
                    )


def _check_numbering(adrs: dict[int, Adr], adr_rel: str, report: Report) -> None:
    if not adrs:
        return
    missing = sorted(set(range(1, max(adrs) + 1)) - set(adrs))
    if missing:
        names = ", ".join(_fmt(n) for n in missing)
        report.error(adr_rel, f"numbering has gaps: {names} missing.", NEW_ADR_FIX)


def _successor(adrs: dict[int, Adr], number: int) -> int:
    seen = set()
    while number in adrs and adrs[number].status == "superseded" and adrs[number].superseded_by:
        if number in seen:
            break
        seen.add(number)
        number = adrs[number].superseded_by
    return number


def _check_references(root: Path, cfg: dict, adrs: dict[int, Adr], report: Report) -> None:
    """Flag instruction files and current specs that still point agents to superseded ADRs."""
    adr_rel = cfg["adr"]["dir"]
    link_re = re.compile(re.escape(adr_rel) + r"/(\d{4})-[\w-]+\.md")
    files: list[Path] = []
    for ref in cfg["adr"]["reference_files"]:
        path = root / ref
        if path.is_dir():
            files.extend(sorted(path.rglob("*.md")))
        elif path.is_file():
            files.append(path)
    for path in files:
        text = read_text(path) or ""
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(text.splitlines(), start=1):
            mentioned = {int(n) for n in REF_RE.findall(line)} | {int(n) for n in link_re.findall(line)}
            for number in sorted(mentioned):
                adr = adrs.get(number)
                if adr is None or adr.status != "superseded":
                    continue
                current = _successor(adrs, number)
                if current in mentioned:
                    continue  # the line already names the current decision
                report.error(
                    f"{rel}:{lineno}",
                    f"refers to {_fmt(number)}, which is superseded by {_fmt(current)}.",
                    f"Point to {_fmt(current)} instead; agents must not apply superseded decisions.",
                )


def check(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="check-adr", description="Validate Architecture Decision Records.")
    parser.add_argument("files", nargs="*", help="ignored; all ADRs are always checked")
    parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    report = Report("check-adr")
    adr_rel = cfg["adr"]["dir"]
    adrs = _collect(root, adr_rel, [s.lower() for s in cfg["adr"]["statuses"]], report)
    _check_links(adrs, report)
    _check_numbering(adrs, adr_rel, report)
    _check_references(root, cfg, adrs, report)
    return report.finish(f"{len(adrs)} ADR(s) in {adr_rel}")


def new(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="maikit adr new", description="Create a proposed ADR from the template.")
    parser.add_argument("title")
    parser.add_argument("--supersedes", type=int, metavar="N", help="number of the ADR this one replaces")
    args = parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    report = Report("adr new")
    adr_rel = cfg["adr"]["dir"]
    adr_dir = root / adr_rel
    template = root / cfg["adr"]["template"]
    if not template.is_file():
        template = adr_dir / "0000-template.md"
    slug = re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")[:60].strip("-")
    if not slug:
        report.error(args.title, "title has no letters or digits.", 'Use a descriptive title, e.g. "Use PostgreSQL".')
    if not template.is_file():
        report.error(cfg["adr"]["template"], "ADR template not found.", "Re-run install.sh or set [adr] template.")
    if report.problems:
        return report.finish()
    numbers = [int(m.group(1)) for p in adr_dir.glob("*.md") if (m := FILE_RE.match(p.name))]
    number = max(numbers, default=0) + 1
    text = template.read_text(encoding="utf-8")
    text = text.replace("{{number}}", f"{number:04d}").replace("{{title}}", args.title).replace("{{date}}", today())
    text = re.sub(r"(?im)^(\s*[-*]?\s*status\s*:\s*).*$", r"\1proposed", text, count=1)
    if args.supersedes:
        text = re.sub(r"(?im)^(\s*[-*]?\s*date\s*:.*)$", rf"\1\n- Supersedes: {_fmt(args.supersedes)}", text, count=1)
    adr_dir.mkdir(parents=True, exist_ok=True)
    path = adr_dir / f"{number:04d}-{slug}.md"
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Created {adr_rel}/{path.name} (status: proposed).")
    if args.supersedes:
        print(
            f"When it is accepted, set {_fmt(args.supersedes)} to 'Status: superseded' and add "
            f"'Superseded by: {_fmt(number)}'."
        )
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["new"]:
        return new(argv[1:])
    if argv[:1] == ["check"]:
        argv = argv[1:]
    return check(argv)
