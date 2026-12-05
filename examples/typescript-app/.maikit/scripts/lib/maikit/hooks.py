"""Claude Code hooks: `maikit hook pre-bash | post-edit | stop`, reading the hook JSON on stdin.

Exit code 2 blocks and feeds stderr back to the agent; for "ask" decisions a JSON answer on
stdout makes Claude Code ask the human. Hooks only run local tools (constitution rule 7).
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
from pathlib import Path

from maikit.commands import NOT_FOUND, relative_to_root, run_on_edit
from maikit.core import find_root, git, is_excluded, load_config, run_shell, tail

BLOCK = 2
WRAPPERS = {"sudo", "command", "env", "time", "nohup", "exec", "xargs"}
DANGEROUS_RM_TARGETS = {"/", "/*", "~", "~/", "~/*", "$HOME", "${HOME}", "$HOME/*", ".", "./", "./*", "..", "*"}
PIPE_TO_SHELL_RE = re.compile(r"\b(curl|wget)\b[^|;&]*\|\s*(sudo\s+)?(ba|z|da)?sh\b")


SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "ash", "fish"}
SUBSHELL_RE = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
MAX_NESTING = 4


def _segments(command: str, depth: int = 0) -> list[list[str]]:
    """Simple commands in a command line, including those hidden in `bash -c "..."`,
    `eval "..."`, `$(...)` and backticks, so wrapping a command does not bypass the rules."""
    result = []
    for seg in _flat_segments(command):
        result.append(seg)
        if depth >= MAX_NESTING:
            continue
        inner = None
        if seg[0] in SHELLS:
            for i, arg in enumerate(seg[1:], start=1):
                if arg.startswith("-") and not arg.startswith("--") and "c" in arg[1:] and i + 1 < len(seg):
                    inner = seg[i + 1]
                    break
        elif seg[0] == "eval" and len(seg) > 1:
            inner = " ".join(seg[1:])
        if inner:
            result.extend(_segments(inner, depth + 1))
    if depth < MAX_NESTING:
        for match in SUBSHELL_RE.finditer(command):
            result.extend(_segments(match.group(1) or match.group(2) or "", depth + 1))
    return result


def _flat_segments(command: str) -> list[list[str]]:
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|")
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        tokens = command.split()
    segments, current = [], []
    for token in tokens:
        if token and set(token) <= set(";&|"):
            segments.append(current)
            current = []
        else:
            current.append(token)
    segments.append(current)
    cleaned = []
    for seg in segments:
        while seg and (seg[0] in WRAPPERS or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", seg[0])):
            seg = seg[1:]
        if seg:
            cleaned.append([os.path.basename(seg[0]), *seg[1:]])
    return cleaned


def _short_flags(args: list[str]) -> str:
    return "".join(a[1:] for a in args if a.startswith("-") and not a.startswith("--"))


def _git_args(seg: list[str]) -> list[str]:
    """Arguments after `git [global options]`."""
    args, i = seg[1:], 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in ("-C", "-c") else 1
    return args[i:]


def _check_rm(seg: list[str]) -> tuple[str, str] | None:
    args = seg[1:]
    recursive = "r" in _short_flags(args).lower() or "--recursive" in args
    targets = [a for a in args if not a.startswith("-")]
    if "--no-preserve-root" in args:
        return "`rm --no-preserve-root` can wipe the whole system.", "Never use --no-preserve-root."
    for target in targets:
        if recursive and (target in DANGEROUS_RM_TARGETS or re.fullmatch(r"/[^/*]+/?", target)):
            return (
                f"`rm -r {target}` deletes a root, home or whole working directory.",
                "Delete specific paths inside the project instead, e.g. `rm -r build/`.",
            )
    return None


def _check_push(args: list[str], protected: list[str]) -> tuple[str, str] | None:
    opts = [a for a in args[1:] if a.startswith("-")]
    positional = [a for a in args[1:] if not a.startswith("-")]
    refspecs = positional[1:]
    force = any(o in ("--force", "-f", "--force-if-includes") or o.startswith("--force-with-lease") for o in opts)
    force = force or "f" in _short_flags(opts) or any(r.startswith("+") for r in refspecs)
    deleting = "--delete" in opts or "-d" in opts or any(r.startswith(":") for r in refspecs)

    def dest(ref: str) -> str:
        ref = ref.lstrip("+").split(":")[-1]
        return ref.removeprefix("refs/heads/")

    hits = [r for r in refspecs if dest(r) in protected]
    names = "/".join(protected)
    if force and (hits or not refspecs):
        return (
            f"force push to a protected branch ({names}) or to an unnamed branch rewrites shared history.",
            "Push to a feature branch and open a pull request: `git push -u origin <feature-branch>`.\n"
            "If a protected branch really must be rewritten, a human does that themselves.",
        )
    if deleting and hits:
        return f"deleting protected branch {hits[0]}.", "A human must delete protected branches themselves."
    if "--mirror" in opts:
        return "`git push --mirror` can overwrite or delete every remote branch.", "Push named branches instead."
    return None


def _ask_reason(seg: list[str]) -> str | None:
    if seg[0] != "git":
        return None
    args = _git_args(seg)
    if not args:
        return None
    sub, rest = args[0], args[1:]
    if sub == "reset" and "--hard" in rest:
        return "`git reset --hard` discards uncommitted work."
    if sub == "clean" and ("f" in _short_flags(rest) or "--force" in rest):
        return "`git clean -f` permanently deletes untracked files."
    if sub in ("checkout", "restore") and "." in rest and "--staged" not in rest:
        return f"`git {sub} .` discards uncommitted changes."
    if sub == "branch" and ("-D" in rest or ("--delete" in rest and "--force" in rest)):
        return "`git branch -D` deletes a branch even when it is not merged."
    if sub == "stash" and rest[:1] in (["drop"], ["clear"]):
        return f"`git stash {rest[0]}` deletes stashed work."
    return None


def pre_bash(data: dict, cfg: dict) -> int:
    command = str((data.get("tool_input") or {}).get("command") or "")
    if not command.strip():
        return 0
    protected = list(cfg["hooks"]["protected_branches"])
    for seg in _segments(command):
        verdict = None
        if seg[0] == "rm":
            verdict = _check_rm(seg)
        elif seg[0] == "git":
            args = _git_args(seg)
            if args[:1] == ["push"]:
                verdict = _check_push(args, protected)
        if verdict:
            reason, fix = verdict
            fix = fix.replace("\n", "\n       ")
            print(f"maikit blocked this command: {reason}\n  Fix: {fix}", file=sys.stderr)
            return BLOCK
    reasons = [r for seg in _segments(command) if (r := _ask_reason(seg))]
    if PIPE_TO_SHELL_RE.search(command):
        reasons.append("piping a download into a shell runs unreviewed remote code.")
    if reasons:
        answer = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "ask",
                "permissionDecisionReason": "maikit: " + " ".join(reasons) + " Confirm only if that is intended.",
            }
        }
        print(json.dumps(answer))
    return 0


def post_edit(data: dict, root: Path, cfg: dict) -> int:
    tool_input = data.get("tool_input") or {}
    name = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not name:
        return 0
    rel = relative_to_root(root, name)
    if rel is None or is_excluded(rel, cfg["exclude"]) or not (root / rel).is_file():
        return 0
    failures = []
    for command, code, output in run_on_edit(root, cfg, rel, cfg["hooks"]["on_edit_timeout_seconds"]):
        if code == NOT_FOUND:
            print(
                f"maikit post-edit: skipped `{command}` (command not found). Install the project's tools so\n"
                "edits are checked immediately; pre-commit and CI still check them.",
                file=sys.stderr,
            )
        elif code != 0:
            failures.append(f"$ {command}\n{tail(output, 30)}")
    if not failures:
        return 0
    print(
        f"maikit post-edit: checks failed for {rel}.\n\n" + "\n\n".join(failures) + "\n\n"
        f"Fix: resolve the problems above in {rel}. A formatter may have rewritten the file:\n"
        "read it again before the next edit.",
        file=sys.stderr,
    )
    return BLOCK


def stop(data: dict, root: Path, cfg: dict) -> int:
    if data.get("stop_hook_active"):
        return 0  # we already blocked once; let the agent report to the human
    command = str(cfg["commands"].get("test_fast") or cfg["commands"].get("test") or "").strip()
    if not command:
        return 0
    status = git(root, "status", "--porcelain")
    if status is not None and not status.strip():
        return 0  # nothing changed, nothing to verify
    timeout = float(cfg["hooks"]["stop_timeout_seconds"])
    code, output = run_shell(command, cwd=root, timeout=timeout)
    if code == 0:
        return 0
    if code == 124:
        print(
            f"maikit stop: `{command}` took longer than {timeout:.0f}s and was not checked.\n"
            "Fix: point commands.test_fast at a faster subset of the tests.",
            file=sys.stderr,
        )
        return 0
    print(
        f"maikit stop: the fast tests fail, so the work is not finished.\n\n$ {command}\n{tail(output, 40)}\n\n"
        "Fix: make these tests pass before finishing. If a failure is unrelated to your change,\n"
        "do not edit the test to hide it: tell the user which test fails and why.",
        file=sys.stderr,
    )
    return BLOCK


def main(argv: list[str]) -> int:
    kinds = ("pre-bash", "post-edit", "stop")
    if len(argv) != 1 or argv[0] not in kinds:
        print(f"maikit hook: expected one of {', '.join(kinds)}.\n  Fix: see .claude/settings.json.", file=sys.stderr)
        return 1
    raw = sys.stdin.read()
    try:
        data = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("maikit hook: stdin is not JSON; nothing checked.", file=sys.stderr)
        return 1
    start = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or None
    root = find_root(start)
    cfg = load_config(root)
    if argv[0] == "pre-bash":
        return pre_bash(data, cfg)
    if argv[0] == "post-edit":
        return post_edit(data, root, cfg)
    return stop(data, root, cfg)
