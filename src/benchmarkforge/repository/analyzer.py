from __future__ import annotations

import ast
import subprocess
import tomllib
from pathlib import Path
from typing import Any


def get_git_info(root: Path) -> dict[str, Any]:
    """Read the current Git commit and working-tree status."""

    def run_git(*args: str) -> str:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    return {
        "commit": run_git("rev-parse", "HEAD"),
        "branch": run_git("branch", "--show-current"),
        "working_tree_clean": not bool(run_git("status", "--porcelain")),
    }


def analyze_repository(repository_path: str | Path) -> dict[str, Any]:
    """Analyze a Python repository and return structured metadata."""

    root = Path(repository_path).resolve()

    if not root.is_dir():
        raise ValueError(f"Repository directory does not exist: {root}")

    pyproject_path = root / "pyproject.toml"
    if not pyproject_path.is_file():
        raise ValueError("Repository does not contain pyproject.toml")

    with pyproject_path.open("rb") as file:
        project_config = tomllib.load(file)

    project_metadata = project_config.get("project", {})

    source_root = root / "src"
    source_files = sorted(
        path for path in source_root.rglob("*.py")
        if "__pycache__" not in path.parts
    ) if source_root.exists() else []

    test_root = root / "tests"
    test_files = sorted(
        path for path in test_root.rglob("test_*.py")
        if "__pycache__" not in path.parts
    ) if test_root.exists() else []

    python_modules = []
    for path in source_files:
        relative_path = path.relative_to(root).as_posix()
        source = path.read_text(encoding="utf-8")

        try:
            ast.parse(source)
            syntax_valid = True
        except SyntaxError:
            syntax_valid = False

        python_modules.append({
            "path": relative_path,
            "syntax_valid": syntax_valid,
            "lines": len(source.splitlines()),
        })

    return {
        "repository_path": str(root),
        "project_name": project_metadata.get("name", root.name),
        "project_version": project_metadata.get("version"),
        "description": project_metadata.get("description"),
        "project_urls": project_metadata.get("urls", {}),
        "language": "Python",
        "source_root": "src",
        "test_root": "tests",
        "source_file_count": len(source_files),
        "test_file_count": len(test_files),
        "python_modules": python_modules,
        "test_files": [
            path.relative_to(root).as_posix()
            for path in test_files
        ],
        "git": get_git_info(root),
    }
