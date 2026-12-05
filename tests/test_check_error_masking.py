"""Scenarios from the check-error-masking change."""

import pytest

from conftest import Project


def check(p: Project, *files: str):
    return p.script("check-error-masking.sh", *files)


@pytest.mark.parametrize(
    "code",
    [
        "try:\n    x()\nexcept ValueError:\n    pass\n",
        "try:\n    x()\nexcept:\n    ...\n",
        "try:\n    x()\nexcept Exception as e:\n    'ignored'\n",
        "import contextlib\nwith contextlib.suppress(Exception):\n    x()\n",
    ],
)
def test_python_swallowed_errors_fail(project: Project, code: str):
    project.write("src/app.py", code)
    res = check(project)
    assert res.code == 1, res.output
    assert "src/app.py:" in res.stderr
    assert "Fix: Handle the error" in res.stderr
    assert "# maikit: allow-error-masking <reason>" in res.stderr


def test_python_handled_errors_pass(project: Project):
    project.write(
        "src/app.py",
        """
        import contextlib, logging
        try:
            x()
        except ValueError as exc:
            logging.warning("bad value: %s", exc)
            raise
        with contextlib.suppress(FileNotFoundError):
            x()
        """,
    )
    assert check(project).code == 0


def test_marker_with_reason_allows_and_without_reason_fails(project: Project):
    project.write(
        "src/a.py",
        "try:\n    x()\nexcept ImportError:  # maikit: allow-error-masking optional dependency\n    pass\n",
    )
    assert check(project).code == 0
    project.write("src/a.py", "try:\n    x()\nexcept ImportError:  # maikit: allow-error-masking\n    pass\n")
    res = check(project)
    assert res.code == 1 and "without a reason" in res.stderr


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("a.js", "try { run(); } catch (e) {}\n"),
        ("a.ts", "try {\n  run();\n} catch (err: unknown) {\n  // ignore\n}\n"),
        ("a.ts", "try { run(); } catch {\n}\n"),
        ("a.js", "fetchIt().catch(() => {});\n"),
        ("a.ts", "fetchIt().catch((e) => undefined);\n"),
        ("a.js", "fetchIt().catch(function () {});\n"),
        ("A.java", "class A { void f() { try { g(); } catch (IOException e) { } } }\n"),
        ("A.cs", "class A { void F() { try { G(); } catch (Exception) { /* nope */ } } }\n"),
        ("a.kt", "fun f() { try { g() } catch (e: Exception) {} }\n"),
        ("a.go", "func f() {\n\terr := g()\n\tif err != nil {\n\t}\n}\n"),
        ("a.go", "func f() {\n\terr := g()\n\t_ = err\n}\n"),
    ],
)
def test_other_languages_swallowed_errors_fail(project: Project, name: str, code: str):
    project.write(f"src/{name}", code)
    res = check(project)
    assert res.code == 1, res.output
    assert f"src/{name}:" in res.stderr
    assert "// maikit: allow-error-masking <reason>" in res.stderr


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("a.ts", "try { run(); } catch (e) { logger.error(e); throw e; }\n"),
        ("a.js", "fetchIt().catch((e) => report(e));\n"),
        ("a.go", 'func f() error {\n\tif err != nil {\n\t\treturn fmt.Errorf("g: %w", err)\n\t}\n}\n'),
        ("a.ts", "try { run(); } catch (e) {} // maikit: allow-error-masking best-effort cleanup\n"),
    ],
)
def test_other_languages_handled_errors_pass(project: Project, name: str, code: str):
    project.write(f"src/{name}", code)
    res = check(project)
    assert res.code == 0, res.output


def test_line_number_points_at_catch(project: Project):
    project.write("src/a.ts", "const a = 1;\n\ntry {\n  run();\n} catch (e) {}\n")
    assert "src/a.ts:5:" in check(project).stderr


def test_explicit_files_and_excludes(project: Project):
    project.config('[error_masking]\nexclude = ["tests/**"]\n')
    project.write("tests/fixture.py", "try:\n    x()\nexcept Exception:\n    pass\n")
    project.write("src/ok.py", "x = 1\n")
    assert check(project).code == 0
    assert check(project, "src/ok.py").code == 0
    project.write("src/bad.js", "try { a() } catch (e) {}\n")
    assert check(project, "src/ok.py").code == 0
    assert check(project, "src/bad.js").code == 1


def test_python_syntax_errors_are_skipped_not_fatal(project: Project):
    project.write("src/broken.py", "def (:\n")
    res = check(project)
    assert res.code == 0 and "syntax errors skipped" in res.stdout
