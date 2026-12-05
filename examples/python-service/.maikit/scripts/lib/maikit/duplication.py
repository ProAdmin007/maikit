"""check-duplication: fail when duplicated code exceeds a threshold (wraps a pinned jscpd)."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import sys
import tempfile
from pathlib import Path

from maikit.core import CONFIG_REL, Report, find_root, load_config, run_shell, tail

JSCPD_VERSION = "5.4.3"
INSTALL_FIX = (
    f"Install the pinned version: `npm install --save-dev jscpd@{JSCPD_VERSION}`\n"
    f"(or `npm i -g jscpd@{JSCPD_VERSION}`), or set MAIKIT_JSCPD to the command to run.\n"
    "pre-commit and the CI workflow install it for you."
)


def _find_jscpd(root: Path) -> str | None:
    env = os.environ.get("MAIKIT_JSCPD")
    if env:
        return env
    for base in (root, Path(__file__).resolve().parents[3]):
        local = base / "node_modules" / ".bin" / "jscpd"
        if local.exists():
            return shlex.quote(local.as_posix())
    return "jscpd" if shutil.which("jscpd") else None


def _required() -> bool:
    """Missing jscpd is an error in CI (CI=true, as GitHub Actions and most CI systems set)
    or with MAIKIT_REQUIRE_JSCPD=1; locally it is skipped so Node.js is not mandatory."""
    truthy = ("1", "true", "yes")
    return any(os.environ.get(v, "").strip().lower() in truthy for v in ("CI", "MAIKIT_REQUIRE_JSCPD"))


def _jscpd_glob(pattern: str) -> str:
    pattern = pattern.lstrip("/")
    return pattern if pattern.startswith("**/") else f"**/{pattern}"


def _include_pattern(paths: list[str]) -> str | None:
    parts = []
    for path in paths:
        path = path.strip().strip("/")
        if path in ("", "."):
            return None
        parts.append(path if "." in Path(path).name and "*" not in path else f"{path}/**")
    return parts[0] if len(parts) == 1 else "{" + ",".join(parts) + "}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="check-duplication", description="Limit duplicated code (jscpd).")
    parser.add_argument("files", nargs="*", help="ignored; the configured paths are always scanned as a whole")
    parser.parse_args(argv)
    root = find_root()
    cfg = load_config(root)
    opts = cfg["duplication"]
    report = Report("check-duplication")
    jscpd = _find_jscpd(root)
    if jscpd is None:
        if _required():
            report.error("jscpd", "not installed, so duplication cannot be measured.", INSTALL_FIX)
            return report.finish()
        print(
            "maikit check-duplication: SKIPPED locally, jscpd (Node.js) not found. CI still enforces this check.\n"
            f"  To run it here: npm install --save-dev jscpd@{JSCPD_VERSION} (requires Node.js)",
            file=sys.stderr,
        )
        return 0
    ignores = ",".join(_jscpd_glob(p) for p in cfg["exclude"] + list(opts["ignore"]))
    out_dir = tempfile.mkdtemp(prefix="maikit-jscpd-")
    try:
        command = [
            jscpd,
            ".",
            "--reporters json",
            f"--output {shlex.quote(Path(out_dir).as_posix())}",
            f"--min-tokens {int(opts['min_tokens'])}",
            f"--min-lines {int(opts['min_lines'])}",
            f"--ignore {shlex.quote(ignores)}",
        ]
        if opts["formats"]:
            command.append(f"--format {shlex.quote(','.join(opts['formats']))}")
        pattern = _include_pattern(list(opts["paths"]))
        if pattern:
            command.append(f"--pattern {shlex.quote(pattern)}")
        code, output = run_shell(" ".join(command), cwd=root, timeout=600)
        report_file = Path(out_dir) / "jscpd-report.json"
        if code != 0 or not report_file.is_file():
            if code == 127:
                report.error("jscpd", "command not found.", INSTALL_FIX)
            else:
                report.error("jscpd", f"failed (exit {code}):\n{tail(output, 15)}", INSTALL_FIX)
            return report.finish()
        data = json.loads(report_file.read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)
    total = data.get("statistics", {}).get("total", {})
    percentage = float(total.get("percentage") or 0.0)
    limit = float(opts["max_percentage"])
    if percentage > limit:
        clones = sorted(data.get("duplicates", []), key=lambda d: -int(d.get("lines", 0)))
        listing = []
        for clone in clones[:10]:
            first, second = clone["firstFile"], clone["secondFile"]
            name1 = first["name"].replace("\\", "/")
            name2 = second["name"].replace("\\", "/")
            listing.append(
                f"  {name1}:{first['start']}-{first['end']}  ==  {name2}:{second['start']}-{second['end']}"
                f"  ({clone.get('lines')} lines)"
            )
        more = f"\n  ... and {len(clones) - 10} more" if len(clones) > 10 else ""
        report.error(
            "duplication",
            f"{percentage:.1f}% of lines are duplicated; the limit is {limit:.1f}%. Largest clones:\n"
            + "\n".join(listing)
            + more,
            "Extract the duplicated logic into one shared function or module and call it from\n"
            "each place (refactor, do not copy). Generated or vendored code belongs in\n"
            f"[duplication] ignore in {CONFIG_REL}; raise max_percentage only with a written reason.",
        )
    return report.finish(f"{percentage:.1f}% duplicated, limit {limit:.1f}%, {total.get('sources', 0)} file(s)")
