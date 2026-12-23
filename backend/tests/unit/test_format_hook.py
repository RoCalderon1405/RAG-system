import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).parents[3]
HOOK = REPO / ".claude" / "hooks" / "format_python.py"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A project with the real ruff settings, in a path with a non-ASCII character."""
    root = tmp_path / "año"
    (root / "backend").mkdir(parents=True)
    shutil.copy(REPO / "backend" / "pyproject.toml", root / "backend")
    return root


def run_hook(project: Path, stdin: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOK)],
        cwd=project,
        input=stdin,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(project)},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def edited(file: Path) -> str:
    return json.dumps({"tool_input": {"file_path": str(file)}}, ensure_ascii=False)


@pytest.mark.unit
def test_edited_python_file_is_formatted(project: Path) -> None:
    file = project / "example.py"
    file.write_text("x   =  1\n")

    result = run_hook(project, edited(file))

    assert result.returncode == 0, result.stderr
    assert file.read_text() == "x = 1\n"


@pytest.mark.unit
def test_long_line_that_formatting_fixes_is_not_reported(project: Path) -> None:
    file = project / "example.py"
    file.write_text(f"values = [{', '.join(['1000'] * 20)}]\n")

    result = run_hook(project, edited(file))

    assert result.returncode == 0, result.stderr
    assert max(len(line) for line in file.read_text().splitlines()) <= 100


@pytest.mark.unit
def test_project_ruff_settings_are_used(project: Path) -> None:
    """Import sorting and lines of up to 100 characters come from backend/pyproject.toml."""
    long_line = f'text = os.path.join(sys.prefix, "{"a" * 60}")\n'
    assert 88 < len(long_line) <= 100
    file = project / "example.py"
    file.write_text(f"import sys\nimport os\n\n{long_line}")

    result = run_hook(project, edited(file))

    assert result.returncode == 0, result.stderr
    assert file.read_text() == f"import os\nimport sys\n\n{long_line}"


@pytest.mark.unit
def test_problem_ruff_cannot_fix_is_reported_to_claude(project: Path) -> None:
    file = project / "example.py"
    file.write_text("print(missing_name)\n")

    result = run_hook(project, edited(file))

    assert result.returncode == 2
    assert "F821" in result.stderr


@pytest.mark.unit
def test_import_not_used_yet_is_kept(project: Path) -> None:
    file = project / "example.py"
    file.write_text("import json\n")

    result = run_hook(project, edited(file))

    assert result.returncode == 0, result.stderr
    assert file.read_text() == "import json\n"


@pytest.mark.unit
@pytest.mark.parametrize("name", ["año/notes.md", "outside.py"])
def test_other_files_are_not_touched(project: Path, name: str) -> None:
    file = project.parent / name
    file.write_text("x   =  1\n")

    result = run_hook(project, edited(file))

    assert result.returncode == 0, result.stderr
    assert file.read_text() == "x   =  1\n"


@pytest.mark.unit
def test_broken_input_is_never_silent(project: Path) -> None:
    result = run_hook(project, "not json")

    assert result.returncode == 2
    assert "format_python hook failed" in result.stderr
