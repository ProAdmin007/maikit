"""check-error-masking: find empty catch/except blocks and other swallowed errors.

Python is parsed with `ast` (exact). Other languages use tolerant patterns that accept
whitespace and comments as "empty"; a block with any statement in it is not reported.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from maikit.core import Report, find_root, is_excluded, list_files, load_config, read_text

MARKER = "maikit: allow-error-masking"
MARKER_RE = re.compile(re.escape(MARKER) + r"(?P<reason>[ \t]+\S.*)?")

_EMPTY = r"(?:\s|//[^\n]*|/\*.*?\*/)*"
C_LIKE = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts", ".java", ".cs", ".kt", ".kts", ".scala"}
C_LIKE |= {".php", ".swift", ".dart"}
PATTERNS: dict[str, list[tuple[re.Pattern[str], str]]] = {
    "c-like": [
        (
            re.compile(r"\bcatch\b\s*(?:\((?:[^()]|\([^()]*\))*\))?\s*\{" + _EMPTY + r"\}", re.S),
            "empty catch block swallows the error",
        ),
        (
            re.compile(
                r"\.catch\(\s*(?:async\s*)?(?:\(\s*[\w$]*\s*(?::\s*[\w$.<>]+)?\s*\)|[\w$]+)\s*=>\s*"
                r"(?:\{" + _EMPTY + r"\}|undefined|null|void\s+0)\s*\)",
                re.S,
            ),
            "promise .catch() handler discards the error",
        ),
        (
            re.compile(r"\.catch\(\s*(?:async\s*)?function\s*[\w$]*\s*\([^)]*\)\s*\{" + _EMPTY + r"\}\s*\)", re.S),
            "promise .catch() handler discards the error",
        ),
    ],
    "go": [
        (
            re.compile(r"\bif\s+err\s*!=\s*nil\s*\{" + _EMPTY + r"\}", re.S),
            "empty `if err != nil {}` ignores the error",
        ),
        (re.compile(r"^\s*_\s*=\s*err\b", re.M), "`_ = err` discards the error"),
    ],
}
BROAD = {"Exception", "BaseException"}


def _fix(comment: str) -> str:
    return (
        "Handle the error: log it with context, re-raise/wrap it, or return an explicit error value.\n"
        f"If ignoring it is truly intended, say why on that line: `{comment} {MARKER} <reason>`."
    )


def _allowed(lines: list[str], first: int, last: int) -> str | None:
    """'ok' when a justified marker covers lines first..last (1-based), 'noreason' when unjustified."""
    for line in lines[max(first - 2, 0) : last]:
        match = MARKER_RE.search(line)
        if match:
            return "ok" if match.group("reason") else "noreason"
    return None


@dataclass
class Finding:
    rel: str
    line: int
    problem: str
    snippet: str
    fix: str

    @property
    def key(self) -> tuple[str, str, str]:
        """Line-independent fingerprint, so a baseline survives code moving around."""
        return (self.rel, self.problem, self.snippet)


def _report(rel, lines, first, last, problem, comment, out: list[Finding]) -> None:
    state = _allowed(lines, first, last)
    if state == "ok":
        return
    snippet = " ".join(lines[first - 1].split())[:70] if first - 1 < len(lines) else ""
    if state == "noreason":
        fix = f"Add the reason after the marker: `{MARKER} <why>`."
        out.append(Finding(rel, first, f"'{MARKER}' without a reason", snippet, fix))
        return
    out.append(Finding(rel, first, problem, snippet, _fix(comment)))


def _is_empty_body(body: list[ast.stmt]) -> bool:
    for stmt in body:
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            if stmt.value.value is Ellipsis or isinstance(stmt.value.value, str):
                continue
        return False
    return True


def _check_python(rel: str, text: str, report: list[Finding]) -> bool:
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return False
    lines = text.splitlines()
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and _is_empty_body(node.body):
            caught = ast.unparse(node.type) if node.type is not None else ""
            what = f"`except {caught}:`" if caught else "bare `except:`"
            last = node.end_lineno or node.lineno
            _report(rel, lines, node.lineno, last, f"{what} with an empty body swallows the error", "#", report)
        elif isinstance(node, ast.withitem):
            call = node.context_expr
            if isinstance(call, ast.Call) and ast.unparse(call.func).split(".")[-1] == "suppress":
                names = {ast.unparse(a).split(".")[-1] for a in call.args}
                if names & BROAD:
                    line = call.lineno
                    _report(rel, lines, line, line, "`suppress(Exception)` silences every error", "#", report)
    return True


def _check_patterns(rel: str, text: str, kind: str, report: list[Finding]) -> None:
    lines = text.splitlines()
    for pattern, problem in PATTERNS[kind]:
        for match in pattern.finditer(text):
            start = match.start() + (len(match.group(0)) - len(match.group(0).lstrip()))
            first = text.count("\n", 0, start) + 1
            last = text.count("\n", 0, match.end()) + 1
            _report(rel, lines, first, last, problem, "//", report)


def supported(rel: str) -> bool:
    suffix = Path(rel).suffix.lower()
    return suffix in C_LIKE or suffix in (".py", ".go")


def check_file(root: Path, rel: str, report: list[Finding]) -> bool:
    """Returns False when the file could not be parsed (and was skipped)."""
    suffix = Path(rel).suffix.lower()
    text = read_text(root / rel)
    if text is None:
        return True
    if suffix == ".py":
        return _check_python(rel, text, report)
    _check_patterns(rel, text, "go" if suffix == ".go" else "c-like", report)
    return True


def _load_baseline(root: Path, rel: str, report: Report) -> Counter:
    path = root / rel
    if not path.is_file():
        return Counter()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return Counter({(f["file"], f["problem"], f["code"]): int(f["count"]) for f in data["findings"]})
    except (ValueError, KeyError, TypeError) as exc:
        report.error(rel, f"unreadable baseline ({exc}).", "Regenerate it: check-error-masking.sh --update-baseline")
        return Counter()


def _write_baseline(root: Path, rel: str, findings: list[Finding]) -> None:
    counts = Counter(f.key for f in findings)
    entries = [{"file": k[0], "problem": k[1], "code": k[2], "count": n} for k, n in sorted(counts.items())]
    data = {"version": 1, "tool": "maikit check-error-masking", "findings": entries}
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="check-error-masking", description="Find empty catch/except blocks and swallowed errors."
    )
    parser.add_argument("files", nargs="*", help="files to check (default: all files under [error_masking] paths)")
    parser.add_argument(
        "--update-baseline",
        action="store_true",
        help="record all current findings in the baseline file; only new findings fail afterwards",
    )
    args = parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    opts = cfg["error_masking"]
    exclude = cfg["exclude"] + opts["exclude"]
    partial = bool(args.files) and not args.update_baseline
    if partial:
        files = []
        for name in args.files:
            path = Path(name).resolve()
            try:
                rel = path.relative_to(root).as_posix()
            except ValueError:
                continue
            if path.is_file() and not is_excluded(rel, exclude):
                files.append(rel)
    else:
        files = list_files(root, opts["paths"], exclude)
    files = [rel for rel in files if supported(rel)]
    findings: list[Finding] = []
    skipped = [rel for rel in files if not check_file(root, rel, findings)]
    baseline_rel = opts["baseline"]
    if args.update_baseline:
        _write_baseline(root, baseline_rel, findings)
        print(
            f"maikit check-error-masking: wrote {len(findings)} finding(s) to {baseline_rel}.\n"
            "Commit it. From now on only new findings fail; fix old ones over time and run\n"
            "--update-baseline again to shrink the file."
        )
        return 0
    report = Report("check-error-masking")
    budget = _load_baseline(root, baseline_rel, report)
    baselined = 0
    for finding in findings:
        if budget[finding.key] > 0:
            budget[finding.key] -= 1
            baselined += 1
            continue
        report.error(f"{finding.rel}:{finding.line}", f"{finding.problem}: `{finding.snippet}`", finding.fix)
    note = f"{len(files)} source file(s)"
    if baselined:
        note += f"; {baselined} known finding(s) in {baseline_rel} ignored"
    stale = sum(n for n in budget.values() if n > 0)
    if stale and not partial:
        note += f"; {stale} baselined finding(s) fixed, run --update-baseline to remove them"
    if skipped:
        note += f"; {len(skipped)} with syntax errors skipped: {', '.join(skipped[:3])}"
    return report.finish(note)
