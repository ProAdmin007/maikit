"""check-spec-links: every non-trivial change links to a spec or ADR, or takes the quick path."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from maikit.core import Report, find_root, git, load_config

TYPE_RE = re.compile(r"^(\w+)(?:\([^)]*\))?!?:")
SKIP_PREFIXES = ("Merge ", "Revert ", "fixup!", "squash!", "amend!")
QUICK_RE = re.compile(r"^\s*Quick-path\s*:\s*(.*?)\s*$", re.IGNORECASE | re.MULTILINE)
ADR_REF_RE = re.compile(r"\bADR[- ]?(\d{1,4})\b", re.IGNORECASE)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


def _numstat_total(output: str | None) -> int:
    total = 0
    for line in (output or "").splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            total += sum(int(p) for p in parts[:2] if p.isdigit())
    return total


def _strip_git_comments(text: str) -> str:
    kept = []
    for line in text.splitlines():
        if line.startswith("# ------------------------ >8"):
            break
        if not line.startswith("#"):
            kept.append(line)
    return "\n".join(kept)


class Linker:
    def __init__(self, root: Path, cfg: dict) -> None:
        self.root = root
        self.cfg = cfg
        self.specs_rel = cfg["specs"]["dir"].strip("/")
        self.adr_rel = cfg["adr"]["dir"].strip("/")
        self.path_re = re.compile(
            rf"(?<![\w/.-])((?:{re.escape(self.specs_rel)}/(?:changes|current)|{re.escape(self.adr_rel)})"
            r"(?:/[\w.-]+)*[\w-])"
        )
        self.limit = int(cfg["spec_links"]["quick_path_max_lines"])
        self.exempt = {t.lower() for t in cfg["spec_links"]["exempt_types"]}

    def _path_exists(self, ref: str) -> bool:
        if (self.root / ref).exists():
            return True
        prefix = f"{self.specs_rel}/changes/"
        if ref.startswith(prefix) and not ref.startswith(prefix + "archive/"):
            change_id, _, rest = ref[len(prefix) :].partition("/")
            archive = self.root / prefix / "archive"
            for match in archive.glob(f"*-{change_id}") if archive.is_dir() else []:
                if not rest or (match / rest).exists():
                    return True  # archived since it was referenced
        return False

    def _adr_exists(self, number: int) -> bool:
        adr_dir = self.root / self.adr_rel
        return adr_dir.is_dir() and any(adr_dir.glob(f"{number:04d}-*.md"))

    def evaluate(self, label: str, text: str, changed_lines: int | None, report: Report) -> None:
        subject = next((line.strip() for line in text.splitlines() if line.strip()), "")
        if subject.startswith(SKIP_PREFIXES):
            return
        match = TYPE_RE.match(subject)
        if match and match.group(1).lower() in self.exempt:
            return
        found, dead = False, []
        for ref in self.path_re.findall(text):
            if self._path_exists(ref):
                found = True
            else:
                dead.append(ref)
        for number in ADR_REF_RE.findall(text):
            if self._adr_exists(int(number)):
                found = True
            else:
                dead.append(f"ADR-{int(number):04d}")
        for ref in dead:
            report.error(
                label,
                f"links to '{ref}', which does not exist.",
                "Correct the path or number, or create it first:\n"
                '`maikit spec new <id>` for a spec, `maikit adr new "<title>"` for an ADR.',
            )
        quick = QUICK_RE.search(text)
        if quick and not found:
            reason = quick.group(1)
            if len(reason) < 10 or reason.startswith("<"):
                report.error(
                    label,
                    "Quick-path without a real reason.",
                    "Write why no spec is needed, e.g. 'Quick-path: fix off-by-one in pagination'.",
                )
            elif changed_lines is not None and changed_lines > self.limit:
                report.error(
                    label,
                    f"uses Quick-path but changes {changed_lines} lines (limit {self.limit}).",
                    "The quick path is for small fixes. Create a change with `maikit spec new <id>`,\n"
                    "link it with 'Spec: specs/changes/<id>', or split the work into smaller commits.",
                )
            return
        if not found and not dead:
            exempt = ", ".join(sorted(self.exempt)) or "none"
            report.error(
                label,
                "does not link to a spec or ADR.",
                f"Add a line such as 'Spec: {self.specs_rel}/changes/<id>' or 'ADR: ADR-0007'.\n"
                f"For a small fix (at most {self.limit} changed lines): 'Quick-path: <why no spec is needed>'.\n"
                f"Commit types that need no link: {exempt}.",
            )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="check-spec-links", description="Require a spec/ADR link or a justified quick path."
    )
    parser.add_argument("message_file", nargs="?", help="commit message file (pre-commit commit-msg stage)")
    parser.add_argument("--commits", metavar="RANGE", help="check every non-merge commit in a git range")
    parser.add_argument("--pr-event", metavar="PATH", help="GitHub event JSON, usually $GITHUB_EVENT_PATH")
    parser.add_argument("--diff-base", metavar="REF", help="with --pr-event: measure quick-path size from REF")
    args = parser.parse_args(argv)
    if sum(bool(x) for x in (args.message_file, args.commits, args.pr_event)) != 1:
        parser.error("give exactly one of: MESSAGE_FILE, --commits RANGE, --pr-event PATH")
    root = find_root()
    linker = Linker(root, load_config(root))
    report = Report("check-spec-links")
    checked = 0
    if args.message_file:
        text = _strip_git_comments(Path(args.message_file).read_text(encoding="utf-8"))
        linker.evaluate("commit message", text, _numstat_total(git(root, "diff", "--cached", "--numstat")), report)
        checked = 1
    elif args.commits:
        shas = git(root, "rev-list", "--no-merges", args.commits)
        if shas is None:
            report.error(
                args.commits, "not a valid git range.", "Use e.g. origin/main..HEAD; fetch with depth 0 in CI."
            )
            return report.finish()
        for sha in shas.split():
            message = git(root, "log", "-1", "--format=%B", sha) or ""
            size = _numstat_total(git(root, "show", "--numstat", "--format=", sha))
            subject = message.strip().splitlines()[0] if message.strip() else ""
            linker.evaluate(f"commit {sha[:8]} ({subject[:60]})", message, size, report)
            checked += 1
    else:
        event = json.loads(Path(args.pr_event).read_text(encoding="utf-8"))
        pull = event.get("pull_request")
        if not pull:
            print("maikit check-spec-links: not a pull request event; nothing to check")
            return 0
        text = HTML_COMMENT_RE.sub("", f"{pull.get('title') or ''}\n\n{pull.get('body') or ''}")
        size = _numstat_total(git(root, "diff", "--numstat", f"{args.diff_base}...HEAD")) if args.diff_base else None
        linker.evaluate("pull request description", text, size, report)
        checked = 1
    return report.finish(f"{checked} message(s)")
