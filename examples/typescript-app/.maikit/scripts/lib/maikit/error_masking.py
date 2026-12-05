"""check-error-masking: find empty catch/except blocks and other swallowed errors.

Python is parsed with `ast` (exact). Other languages use tolerant patterns that accept
whitespace and comments as "empty"; a block with any statement in it is not reported.
"""

from __future__ import annotations

import argparse
import ast
import re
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


def _report(rel, lines, first, last, problem, comment, report) -> None:
    state = _allowed(lines, first, last)
    if state == "ok":
        return
    if state == "noreason":
        report.error(
            f"{rel}:{first}", f"'{MARKER}' without a reason.", f"Add the reason after the marker: `{MARKER} <why>`."
        )
        return
    snippet = " ".join(lines[first - 1].split())[:70] if first - 1 < len(lines) else ""
    report.error(f"{rel}:{first}", f"{problem}: `{snippet}`", _fix(comment))


def _is_empty_body(body: list[ast.stmt]) -> bool:
    for stmt in body:
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            if stmt.value.value is Ellipsis or isinstance(stmt.value.value, str):
                continue
        return False
    return True


def _check_python(rel: str, text: str, report: Report) -> bool:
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


def _check_patterns(rel: str, text: str, kind: str, report: Report) -> None:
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


def check_file(root: Path, rel: str, report: Report) -> bool:
    """Returns False when the file could not be parsed (and was skipped)."""
    suffix = Path(rel).suffix.lower()
    text = read_text(root / rel)
    if text is None:
        return True
    if suffix == ".py":
        return _check_python(rel, text, report)
    _check_patterns(rel, text, "go" if suffix == ".go" else "c-like", report)
    return True


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="check-error-masking", description="Find empty catch/except blocks and swallowed errors."
    )
    parser.add_argument("files", nargs="*", help="files to check (default: all files under [error_masking] paths)")
    args = parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    opts = cfg["error_masking"]
    exclude = cfg["exclude"] + opts["exclude"]
    if args.files:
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
    report = Report("check-error-masking")
    skipped = [rel for rel in files if not check_file(root, rel, report)]
    note = f"{len(files)} source file(s)"
    if skipped:
        note += f"; {len(skipped)} with syntax errors skipped: {', '.join(skipped[:3])}"
    return report.finish(note)
