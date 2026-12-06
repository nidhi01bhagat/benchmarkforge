import json
from pathlib import Path

import pytest

from benchmarkforge.repository.analyzer import analyze_repository


def test_analyzer_reads_repository_metadata(tmp_path: Path):
    (tmp_path / "src" / "demo").mkdir(parents=True)
    (tmp_path / "tests").mkdir()

    (tmp_path / "pyproject.toml").write_text(
        """
[project]
name = "demo-project"
version = "1.0.0"
description = "A test project"
""",
        encoding="utf-8",
    )

    (tmp_path / "src" / "demo" / "module.py").write_text(
        "def hello():\n    return 'hello'\n",
        encoding="utf-8",
    )

    (tmp_path / "tests" / "test_module.py").write_text(
        "def test_hello():\n    assert True\n",
        encoding="utf-8",
    )

    import subprocess

    subprocess.run(["git", "init", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "add", "."],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "commit", "-m", "Initial commit"],
        check=True,
        capture_output=True,
    )

    result = analyze_repository(tmp_path)

    assert result["project_name"] == "demo-project"
    assert result["project_version"] == "1.0.0"
    assert result["source_file_count"] == 1
    assert result["test_file_count"] == 1
    assert result["python_modules"][0]["syntax_valid"] is True
    assert result["git"]["working_tree_clean"] is True


def test_analyzer_rejects_missing_repository(tmp_path: Path):
    missing = tmp_path / "missing"

    with pytest.raises(ValueError, match="does not exist"):
        analyze_repository(missing)


def test_analyzer_rejects_missing_pyproject(tmp_path: Path):
    with pytest.raises(ValueError, match="pyproject.toml"):
        analyze_repository(tmp_path)
