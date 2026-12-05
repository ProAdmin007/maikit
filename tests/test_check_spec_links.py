"""Scenarios from the check-spec-links change."""

import json

import pytest

from conftest import Project


@pytest.fixture
def repo(project: Project) -> Project:
    project.git_init()
    project.write("specs/changes/add-export/spec.md", "spec\n")
    project.write("specs/changes/archive/2026-11-01-old-change/spec.md", "spec\n")
    project.write("docs/adr/0001-use-python.md", "# ADR-0001: Use Python\n")
    project.write("src/app.py", "x = 1\n")
    project.commit_all("chore: initial")
    return project


def msg(p: Project, text: str):
    p.write("MSG", text)
    return p.script("check-spec-links.sh", "MSG")


def test_spec_path_passes(repo: Project):
    res = msg(repo, "feat: export orders\n\nSpec: specs/changes/add-export\n")
    assert res.code == 0, res.output


def test_archived_change_reference_passes(repo: Project):
    assert msg(repo, "feat: thing\n\nSpec: specs/changes/old-change\n").code == 0


def test_archived_change_lookup_needs_exact_id(repo: Project):
    # "change" is a suffix of the archived "old-change", but a different id.
    res = msg(repo, "feat: thing\n\nSpec: specs/changes/change\n")
    assert res.code == 1 and "'specs/changes/change', which does not exist" in res.stderr


def test_adr_number_passes(repo: Project):
    assert msg(repo, "refactor: move parser\n\nSee ADR-0001.\n").code == 0


def test_missing_link_fails_with_fix(repo: Project):
    res = msg(repo, "feat: export orders\n")
    assert res.code == 1
    assert "does not link to a spec or ADR" in res.stderr
    assert "Fix: Add a line such as 'Spec: specs/changes/<id>'" in res.stderr


def test_dead_links_fail(repo: Project):
    res = msg(repo, "feat: x\n\nSpec: specs/changes/nope\nADR-0042\n")
    assert res.code == 1
    assert "'specs/changes/nope', which does not exist" in res.stderr
    assert "'ADR-0042', which does not exist" in res.stderr


def test_exempt_types_and_merges_pass(repo: Project):
    assert msg(repo, "docs: fix typo\n").code == 0
    assert msg(repo, "Merge branch 'x'\n").code == 0


def test_git_comment_lines_are_ignored(repo: Project):
    res = msg(repo, "feat: x\n# Spec: specs/changes/add-export\n")
    assert res.code == 1


def test_quick_path_small_change_passes(repo: Project):
    repo.write("src/app.py", "x = 2\n")
    repo.git("add", "-A")
    assert msg(repo, "fix: off by one\n\nQuick-path: one-character fix in a constant\n").code == 0


def test_quick_path_needs_reason(repo: Project):
    res = msg(repo, "fix: x\n\nQuick-path: <reason>\n")
    assert res.code == 1 and "without a real reason" in res.stderr


def test_quick_path_too_large_fails(repo: Project):
    repo.config("[spec_links]\nquick_path_max_lines = 5\n")
    repo.write("src/big.py", "".join(f"v{i} = {i}\n" for i in range(20)))
    repo.git("add", "src/big.py")
    res = msg(repo, "fix: many things\n\nQuick-path: small cleanup of constants\n")
    assert res.code == 1
    assert "changes 20 lines (limit 5)" in res.stderr
    assert "maikit spec new <id>" in res.stderr


def test_commit_range_names_offending_commit(repo: Project):
    repo.write("src/a.py", "a = 1\n")
    repo.commit_all("feat: linked\n\nSpec: specs/changes/add-export")
    repo.write("src/b.py", "b = 1\n")
    repo.commit_all("feat: unlinked work")
    res = repo.script("check-spec-links.sh", "--commits", "HEAD~2..HEAD")
    assert res.code == 1
    assert "(feat: unlinked work)" in res.stderr
    assert "(feat: linked)" not in res.stderr


def test_pull_request_event(repo: Project):
    body = "<!-- Spec: specs/changes/add-export -->\nWhy: because.\n"
    repo.write("event.json", json.dumps({"pull_request": {"title": "Add export", "body": body}}))
    res = repo.script("check-spec-links.sh", "--pr-event", "event.json", "--diff-base", "HEAD")
    assert res.code == 1, "links inside HTML comments (template hints) must not count"
    body = "Spec/ADR: specs/changes/add-export\n"
    repo.write("event.json", json.dumps({"pull_request": {"title": "Add export", "body": body}}))
    assert repo.script("check-spec-links.sh", "--pr-event", "event.json").code == 0


def test_non_pull_request_event_is_skipped(repo: Project):
    repo.write("event.json", json.dumps({"ref": "refs/heads/main"}))
    res = repo.script("check-spec-links.sh", "--pr-event", "event.json")
    assert res.code == 0 and "nothing to check" in res.stdout
