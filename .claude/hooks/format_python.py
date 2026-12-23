"""PostToolUse hook: format and lint the Python file Claude has just edited.

Claude Code sends the tool call as JSON on stdin. Exit codes:
0 = nothing to say · 2 = Claude reads stderr and must fix the problem.
The edit has already happened, so this hook corrects; it cannot block.
"""

import json
import os
import subprocess
import sys
from pathlib import Path


def run_ruff(backend: Path, *args: str) -> str:
    """Run the project's ruff from backend/, like `make lint`. Return its output if it fails."""
    result = subprocess.run(
        [sys.executable, "-m", "ruff", *args],
        cwd=backend,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return "" if result.returncode == 0 else result.stdout + result.stderr


def report(message: str) -> int:
    """Send `message` to Claude as UTF-8 (Windows would use another encoding)."""
    sys.stderr.buffer.write(message.encode("utf-8"))
    return 2


def main() -> int:
    root = Path(os.environ["CLAUDE_PROJECT_DIR"]).resolve()
    # Read bytes: on Windows, text stdin is not UTF-8 and would corrupt paths like "año".
    file = Path(json.loads(sys.stdin.buffer.read())["tool_input"]["file_path"]).resolve()
    if file.suffix != ".py" or not file.is_relative_to(root):
        return 0

    # Format first, so ruff does not report long lines that formatting fixes.
    run_ruff(root / "backend", "format", str(file))
    # F401 (unused import) is left to `make lint`: Claude often adds an import one
    # edit before the code that uses it, and --fix would delete it in between.
    problems = run_ruff(root / "backend", "check", "--fix", "--ignore", "F401", str(file))
    problems += run_ruff(root / "backend", "format", str(file))
    return report(problems) if problems else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # a broken hook must be seen, never silent
        sys.exit(report(f"format_python hook failed: {error!r}"))
