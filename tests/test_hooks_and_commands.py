"""Scenarios from the enforcement-hooks change: maikit run, on-edit and Claude Code hooks."""

import json

import pytest

from conftest import Project


def hook(p: Project, kind: str, payload: dict):
    return p.maikit("hook", kind, stdin=json.dumps(payload), env={"CLAUDE_PROJECT_DIR": str(p.root)})


def bash(p: Project, command: str):
    return hook(p, "pre-bash", {"tool_name": "Bash", "tool_input": {"command": command}})


# ------------------------------------------------------------------ maikit run / on-edit


def test_run_executes_configured_commands(project: Project):
    project.config('[commands]\nlint = "echo linting-ok"\ntest = ""\n')
    res = project.maikit("run", "lint", "test")
    assert res.code == 0, res.output
    assert "linting-ok" in res.stdout
    assert "skipped, commands.test is empty" in res.stdout


def test_run_reports_failures_and_unknown_names(project: Project):
    project.config('[commands]\nlint = "echo broken >&2; exit 3"\n')
    res = project.maikit("run", "lint", "deploy")
    assert res.code == 1
    assert "`echo broken >&2; exit 3` exited with 3" in res.stderr
    assert "deploy: unknown command name" in res.stderr


def test_on_edit_runs_only_matching_commands(project: Project):
    project.config('[[on_edit]]\npattern = "*.py"\nrun = ["echo checked {file} >> log.txt"]\n')
    project.write("src/a.py", "x = 1\n")
    project.write("src/b.js", "x = 1\n")
    res = project.maikit("on-edit", "src/a.py", "src/b.js")
    assert res.code == 0, res.output
    assert project.read("log.txt").strip() == "checked src/a.py"


def test_on_edit_batches_files_per_command(project: Project):
    project.config('[[on_edit]]\npattern = "*.py"\nrun = ["echo {file} >> log.txt"]\n')
    for name in ("a.py", "b.py", "c.py"):
        project.write(name, "x = 1\n")
    res = project.maikit("on-edit", "a.py", "b.py", "c.py")
    assert res.code == 0, res.output
    assert project.read("log.txt").strip() == "a.py b.py c.py"


def test_on_edit_failure_and_missing_tool(project: Project):
    project.config('[[on_edit]]\npattern = "*.py"\nrun = ["false", "no-such-tool-xyz {file}"]\n')
    project.write("a.py", "x = 1\n")
    res = project.maikit("on-edit", "a.py")
    assert res.code == 1
    assert "`false` exited with 1" in res.stderr
    assert "command not found" in res.stderr


# ------------------------------------------------------------------ PreToolUse Bash


@pytest.mark.parametrize(
    "command",
    [
        "rm -rf /",
        "rm -fr ~",
        "sudo rm -rf --no-preserve-root /",
        "cd /tmp && rm -r -f $HOME",
        "rm -rf /etc",
        "rm -Rf .",
        "git push --force origin main",
        "git push -f origin HEAD:main",
        "git push origin +master",
        "git push --force-with-lease",
        "git -C repo push --force",
        "git push origin --delete main",
        'bash -c "git push --force origin main"',
        "sh -c 'rm -rf /'",
        'bash -lc "cd repo && git push -f origin main"',
        "env bash -c \"bash -c 'rm -rf ~'\"",
        'eval "git push --force origin main"',
        "echo $(git push -f origin main)",
        "x=`rm -rf /`",
    ],
)
def test_destructive_commands_are_blocked(project: Project, command: str):
    res = bash(project, command)
    assert res.code == 2, (command, res.output)
    assert "maikit blocked this command" in res.stderr
    assert "Fix:" in res.stderr


@pytest.mark.parametrize(
    "command",
    [
        "rm -rf build/ node_modules",
        "rm file.txt",
        "git push origin feature/x",
        "git push --force-with-lease origin feature/x",
        "git status && git diff",
        "echo 'rm -rf /'",
        'bash -c "git status"',
        "bash script.sh --force",
        "",
    ],
)
def test_safe_commands_pass_silently(project: Project, command: str):
    res = bash(project, command)
    assert res.code == 0, (command, res.output)
    assert res.stdout.strip() == ""


@pytest.mark.parametrize(
    "command",
    [
        "git reset --hard HEAD~1",
        "git clean -fdx",
        "git checkout -- .",
        "git branch -D old",
        "git stash clear",
        'bash -c "git reset --hard"',
        "curl -sSL https://example.invalid/install.sh | bash",
    ],
)
def test_risky_commands_ask_the_human(project: Project, command: str):
    res = bash(project, command)
    assert res.code == 0, res.output
    answer = json.loads(res.stdout)["hookSpecificOutput"]
    assert answer["permissionDecision"] == "ask"
    assert answer["permissionDecisionReason"].startswith("maikit:")


def test_protected_branches_are_configurable(project: Project):
    project.config('[hooks]\nprotected_branches = ["trunk"]\n')
    assert bash(project, "git push -f origin trunk").code == 2
    assert bash(project, "git push -f origin main").code == 0


# ------------------------------------------------------------------ PostToolUse edit


def test_post_edit_runs_formatter_and_lint(project: Project):
    project.config('[[on_edit]]\npattern = "*.py"\nrun = ["echo fmt {file} >> log.txt"]\n')
    project.write("src/a.py", "x = 1\n")
    res = hook(project, "post-edit", {"tool_name": "Edit", "tool_input": {"file_path": str(project.root / "src/a.py")}})
    assert res.code == 0, res.output
    assert project.read("log.txt").strip() == "fmt src/a.py"


def test_post_edit_lint_failure_blocks_with_output(project: Project):
    project.config('[[on_edit]]\npattern = "*.py"\nrun = ["echo \'E501 line too long\'; exit 1"]\n')
    project.write("a.py", "x = 1\n")
    res = hook(project, "post-edit", {"tool_name": "Write", "tool_input": {"file_path": str(project.root / "a.py")}})
    assert res.code == 2
    assert "E501 line too long" in res.stderr
    assert "Fix: resolve the problems above in a.py" in res.stderr


def test_post_edit_missing_tool_and_outside_files_do_not_block(project: Project, tmp_path):
    project.config('[[on_edit]]\npattern = "*.py"\nrun = ["no-such-formatter-xyz {file}"]\n')
    project.write("a.py", "x = 1\n")
    res = hook(project, "post-edit", {"tool_input": {"file_path": str(project.root / "a.py")}})
    assert res.code == 0 and "command not found" in res.stderr
    outside = tmp_path / "elsewhere.py"
    outside.write_text("x = 1\n")
    assert hook(project, "post-edit", {"tool_input": {"file_path": str(outside)}}).code == 0


# ------------------------------------------------------------------ Stop


def test_stop_blocks_when_fast_tests_fail(project: Project):
    project.git_init()
    project.config("[commands]\ntest_fast = \"echo '1 failed: test_total'; exit 1\"\n")
    res = hook(project, "stop", {"stop_hook_active": False})
    assert res.code == 2
    assert "1 failed: test_total" in res.stderr
    assert "Fix: make these tests pass" in res.stderr


def test_stop_passes_when_tests_pass_or_already_active_or_clean(project: Project):
    project.git_init()
    project.config('[commands]\ntest_fast = "exit 0"\n')
    assert hook(project, "stop", {}).code == 0
    project.config('[commands]\ntest_fast = "exit 1"\n')
    assert hook(project, "stop", {"stop_hook_active": True}).code == 0
    project.commit_all("chore: clean tree")
    assert hook(project, "stop", {}).code == 0, "a clean tree needs no test run"
