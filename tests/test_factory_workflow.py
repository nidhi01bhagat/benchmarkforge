import json
import subprocess
from pathlib import Path

import pytest

from benchmarkforge.cli import main
from benchmarkforge.validation.candidates import validate_candidates


def _create_repository(root: Path) -> Path:
    (root / "src" / "demo_app").mkdir(parents=True)
    (root / "tests").mkdir()
    (root / "pyproject.toml").write_text(
        """
[project]
name = "demo-app"
version = "1.2.3"
description = "A small demo application"

[project.urls]
Source = "https://github.com/example/demo-app.git"
""",
        encoding="utf-8",
    )
    (root / "src" / "demo_app" / "greetings.py").write_text(
        "def format_greeting(name: str) -> str:\n"
        "    return f'Hello, {name}!'\n",
        encoding="utf-8",
    )
    (root / "tests" / "test_greetings.py").write_text(
        "from demo_app.greetings import format_greeting\n\n"
        "def test_format_greeting():\n"
        "    assert format_greeting('Ada') == 'Hello, Ada!'\n",
        encoding="utf-8",
    )

    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(
        ["git", "-C", str(root), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(root), "config", "user.name", "Factory Test"],
        check=True,
    )
    subprocess.run(["git", "-C", str(root), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(root), "commit", "-m", "Initial project"],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "remote",
            "add",
            "origin",
            "https://github.com/example/demo-app.git",
        ],
        check=True,
    )
    return root


def test_cli_analyzes_validates_and_generates_harbor_scaffold(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    repository = _create_repository(tmp_path / "demo")
    history_root = tmp_path / "history"
    previous_task = history_root / "BF-007"
    previous_task.mkdir(parents=True)
    (previous_task / "task.toml").write_text(
        '[task]\nname = "benchmarkforge/BF-007"\ndescription = "Previous feature"\n',
        encoding="utf-8",
    )

    candidate_file = tmp_path / "candidates.json"
    candidate_file.write_text(
        json.dumps(
            {
                "candidates": [
                    {
                        "id": "GREET-01",
                        "title": "Configurable greeting templates",
                        "area": "greeting API",
                        "scope": "feature-development",
                        "proposal": (
                            "Add configurable greeting templates to the public "
                            "formatter."
                        ),
                        "source": ["src/demo_app/greetings.py:format_greeting"],
                        "tests": ["tests/test_greetings.py"],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    output_root = tmp_path / "output"
    result = main(
        [
            "run",
            str(repository),
            "--output-root",
            str(output_root),
            "--history-root",
            str(history_root),
            "--candidate-file",
            str(candidate_file),
        ]
    )
    captured = capsys.readouterr()

    assert result == 0
    assert "Manual review" in captured.out
    package = output_root / "BF-008"
    assert package.is_dir()
    assert (package / "task.toml").is_file()
    assert (package / "environment" / "Dockerfile").is_file()
    assert (package / "solution" / "solve.sh").is_file()
    assert not (package / "solution" / "reference.patch").exists()
    assert not (package / "tests" / "test_feature.py").exists()

    evidence = json.loads(
        (package / "validation-evidence.json").read_text(encoding="utf-8")
    )
    assert evidence["repository"]["source_file_count"] == 1
    assert evidence["repository"]["test_file_count"] == 1
    assert evidence["candidate_validation"]["eligible_count"] == 1
    assert evidence["reference_patch_generated"] is False
    assert evidence["feature_tests_generated"] is False
    assert evidence["harbor_validation"]["oracle"] == "not_run"


def test_candidate_validation_rejects_duplicate_and_nonfeature_scope(
    tmp_path: Path,
):
    history = tmp_path / "history" / "BF-003"
    history.mkdir(parents=True)
    (history / "task.toml").write_text(
        '[task]\nname = "benchmarkforge/BF-003"\n'
        'description = "Add greeting templates"\n',
        encoding="utf-8",
    )
    (history / "instruction.md").write_text(
        "# Add greeting templates\n", encoding="utf-8"
    )

    candidate = {
        "id": "BF-003",
        "title": "Greeting templates",
        "proposal": "Add greeting templates to the application.",
        "scope": "documentation-only",
        "source_evidence": [{"exists": True, "symbol_exists": True}],
        "test_evidence": [
            {"exists": True, "links_candidate_source": True}
        ],
    }

    result = validate_candidates([candidate], tmp_path / "history")
    checks = result["candidates"][0]["validation"]["checks"]

    assert result["eligible_count"] == 0
    assert checks["unique_candidate_id"] is False
    assert checks["unique_feature"] is False
    assert checks["feature_development_scope"] is False
