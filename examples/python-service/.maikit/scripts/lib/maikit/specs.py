"""Spec changes (ADR-0006): create one from the template, archive a finished one."""

from __future__ import annotations

import argparse
import re
import shutil

from maikit.core import Report, find_root, load_config, today

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")
OPEN_TASK_RE = re.compile(r"^\s*[-*]\s+\[ \]\s*(.*)$", re.MULTILINE)
CAPABILITY_RE = re.compile(r"^Capability:\s*([a-z0-9][a-z0-9-]*)\s*$", re.MULTILINE)
SCENARIO_RE = re.compile(r"^#{2,6}\s+Scenario:", re.MULTILINE)
REQUIRED_FILES = ("proposal.md", "spec.md", "tasks.md")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="maikit spec", description="Manage spec changes.")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("new", help="create specs/changes/<id>/ from the template").add_argument("id")
    sub.add_parser("archive", help="validate and archive a finished change").add_argument("id")
    args = parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    specs_dir = root / cfg["specs"]["dir"]
    if args.action == "new":
        return _new(root, cfg, specs_dir, args.id)
    return _archive(specs_dir, cfg["specs"]["dir"], args.id)


def _archived(specs_dir, change_id):
    archive = specs_dir / "changes" / "archive"
    return sorted(archive.glob(f"*-{change_id}")) if archive.is_dir() else []


def _new(root, cfg, specs_dir, change_id) -> int:
    report = Report("spec new")
    rel = f"{cfg['specs']['dir']}/changes/{change_id}"
    target = specs_dir / "changes" / change_id
    template = root / cfg["specs"]["template_dir"]
    if not ID_RE.match(change_id):
        report.error(change_id, "invalid change id.", "Use lowercase kebab-case, e.g. add-order-export.")
    elif target.exists() or _archived(specs_dir, change_id):
        report.error(rel, "a change with this id already exists (open or archived).", "Pick another id.")
    elif not template.is_dir():
        report.error(
            cfg["specs"]["template_dir"],
            "spec template folder not found.",
            "Re-run install.sh, or point [specs] template_dir in .maikit/config.toml to it.",
        )
    if report.problems:
        return report.finish()
    target.mkdir(parents=True)
    for src in sorted(template.iterdir()):
        if src.is_file():
            text = src.read_text(encoding="utf-8")
            text = text.replace("{{id}}", change_id).replace("{{date}}", today())
            (target / src.name).write_text(text, encoding="utf-8")
    print(f"Created {rel}/ (proposal.md, spec.md, tasks.md).")
    print("Next: write the proposal, scenarios and tasks; get them reviewed before coding.")
    return 0


def _archive(specs_dir, specs_rel, change_id) -> int:
    report = Report("spec archive")
    rel = f"{specs_rel}/changes/{change_id}"
    change = specs_dir / "changes" / change_id
    if not change.is_dir():
        report.error(rel, "change folder not found.", f"Check the id; open changes live in {specs_rel}/changes/.")
        return report.finish()
    for name in REQUIRED_FILES:
        if not (change / name).is_file():
            report.error(
                f"{rel}/{name}", "required file is missing.", f"Create it from {specs_rel}/changes/_template/."
            )
    if report.problems:
        return report.finish()
    tasks = (change / "tasks.md").read_text(encoding="utf-8")
    for task in OPEN_TASK_RE.findall(tasks):
        report.error(
            f"{rel}/tasks.md",
            f"open task: {task.strip()}",
            "Finish the task and mark it [x], or move it to a new change and remove it here.",
        )
    spec = (change / "spec.md").read_text(encoding="utf-8")
    if not SCENARIO_RE.search(spec):
        report.error(
            f"{rel}/spec.md",
            "no '#### Scenario:' found.",
            "Add at least one GIVEN/WHEN/THEN scenario; each scenario maps to a test.",
        )
    match = CAPABILITY_RE.search(spec)
    if not match:
        report.error(
            f"{rel}/spec.md",
            "missing or placeholder 'Capability:' line.",
            "Set 'Capability: <name>' to the folder in specs/current/ this change updates.",
        )
    else:
        cap = match.group(1)
        current = specs_dir / "current" / cap / "spec.md"
        current_rel = f"{specs_rel}/current/{cap}/spec.md"
        if not current.is_file():
            report.error(
                current_rel,
                "the current spec for this capability does not exist.",
                f"Create {current_rel} with the merged requirements and a 'Changes' list naming '{change_id}'.",
            )
        elif not re.search(rf"(?<![\w-]){re.escape(change_id)}(?![\w-])", current.read_text(encoding="utf-8")):
            report.error(
                current_rel,
                f"does not mention change '{change_id}'.",
                f"Merge the requirements from {rel}/spec.md into it and add '{change_id}' under 'Changes'.",
            )
    if report.problems:
        return report.finish()
    dest = specs_dir / "changes" / "archive" / f"{today()}-{change_id}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(change), str(dest))
    print(f"Archived {rel} -> {specs_rel}/changes/archive/{dest.name}")
    return 0
