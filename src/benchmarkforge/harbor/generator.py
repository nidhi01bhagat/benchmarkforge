from __future__ import annotations

import json
import re
import shlex
import subprocess
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


def _json_text(value: Any) -> str:
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def _toml_string(value: str) -> str:
    return json.dumps(value)


def _repository_url(repository_path: Path, analysis: dict[str, Any]) -> str | None:
    remote = subprocess.run(
        ["git", "-C", str(repository_path), "remote", "get-url", "origin"],
        capture_output=True,
        text=True,
        check=False,
    )
    candidates = [remote.stdout.strip(), analysis["project_urls"].get("Source", "")]

    for candidate in candidates:
        if not candidate or "\n" in candidate or "\r" in candidate:
            continue

        parsed = urlsplit(candidate)
        if parsed.scheme in {"https", "http", "ssh", "git"} and parsed.netloc:
            if parsed.username or parsed.password:
                continue
            return candidate

        if re.fullmatch(r"git@[^:\s]+:[\w./-]+", candidate):
            return candidate

    return None


def _repository_name(repository_url: str | None, project_name: str) -> str:
    if repository_url is not None:
        parsed = urlsplit(repository_url)
        path = parsed.path if parsed.path else repository_url.split(":", 1)[-1]
        parts = [part for part in path.strip("/").removesuffix(".git").split("/") if part]
        if len(parts) >= 2:
            return "/".join(parts[-2:])

    return project_name.replace("_", "-")


def _next_task_id(*roots: Path) -> str:
    task_numbers = []

    for root in roots:
        if not root.is_dir():
            continue

        for path in root.glob("BF-*"):
            match = re.fullmatch(r"BF-(\d+)", path.name)
            if match:
                task_numbers.append(int(match.group(1)))

    number = max(task_numbers, default=0) + 1
    return f"BF-{number:03d}"


def _toml_list(values: list[str]) -> str:
    return "[" + ", ".join(_toml_string(value) for value in values) + "]"


def _task_config(
    task_id: str,
    candidate: dict[str, Any],
    analysis: dict[str, Any],
    repository_name: str,
) -> str:
    project_name = analysis["project_name"]
    release = str(analysis["project_version"] or "unknown")
    description = f'{candidate["title"]} in {project_name}'
    keywords = sorted(
        word
        for word in {
            "benchmarkforge",
            *re.findall(r"[a-z0-9]+", str(candidate.get("area", "")).lower()),
            *re.findall(r"[a-z0-9]+", str(candidate["title"]).lower()),
        }
        if word not in {"a", "and", "for", "in", "of", "the", "to"}
    )
    return f'''schema_version = "1.4"

[task]
name = {_toml_string(f"benchmarkforge/{task_id}")}
version = "1.0.0"
description = {_toml_string(description)}
keywords = {_toml_list(keywords)}

[[task.authors]]
name = "BenchmarkForge"
email = "noreply@benchmarkforge.local"

[metadata]
repository = {_toml_string(repository_name)}
release = {_toml_string(release)}
base_commit = {_toml_string(analysis["git"]["commit"])}

[verifier]
timeout_sec = 900.0
environment_mode = "shared"

[agent]
timeout_sec = 900.0

[environment]
network_mode = "public"
build_timeout_sec = 600.0
os = "linux"
cpus = 2
memory_mb = 4096
'''


def _environment_dockerfile(
    repository_url: str | None, base_commit: str
) -> str:
    if repository_url is None:
        clone_line = (
            "ARG REPOSITORY_URL\n"
            'RUN test -n "$REPOSITORY_URL" \\\n'
            '    && git clone "$REPOSITORY_URL" /app \\\n'
            f"    && git -C /app checkout {base_commit}"
        )
    else:
        clone_line = (
            f"RUN git clone {shlex.quote(repository_url)} /app \\\n"
            f"    && git -C /app checkout {base_commit}"
        )

    return f'''FROM python:3.12-slim

RUN apt-get update \\
    && apt-get install -y --no-install-recommends git ca-certificates \\
    && rm -rf /var/lib/apt/lists/*

{clone_line}

WORKDIR /app

RUN python -m pip install --no-cache-dir -e . pytest==8.4.1
'''


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def generate_harbor_scaffold(
    *,
    repository_path: str | Path,
    analysis: dict[str, Any],
    test_links: dict[str, Any],
    candidates_report: dict[str, Any],
    validation_report: dict[str, Any],
    selected_candidate: dict[str, Any],
    output_root: str | Path,
    history_root: str | Path,
) -> Path:
    """Create a Harbor-shaped scaffold without inventing tests or a patch."""
    repo_root = Path(repository_path).resolve()
    output_root = Path(output_root).resolve()
    history_root = Path(history_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    task_id = _next_task_id(history_root, output_root)
    package_dir = output_root / task_id
    while package_dir.exists():
        number = int(task_id.split("-", 1)[1]) + 1
        task_id = f"BF-{number:03d}"
        package_dir = output_root / task_id

    repository_url = _repository_url(repo_root, analysis)
    repository_name = _repository_name(repository_url, analysis["project_name"])
    candidate = selected_candidate
    instruction = f'''# {candidate["title"]}

Repository: {analysis["project_name"]} {analysis["project_version"] or ""}
Baseline commit: `{analysis["git"]["commit"]}`

## Candidate proposal

{candidate["proposal"]}

## Evidence references

Source:
{chr(10).join(f"- `{item}`" for item in candidate["source"])}

Tests:
{chr(10).join(f"- `{item}`" for item in candidate["tests"])}

## Manual review and implementation required

This scaffold is not an approved feature specification. A reviewer must
confirm novelty, define observable behavior and acceptance criteria, add
feature tests, implement the feature, and create `solution/reference.patch`.
No reference patch or feature tests were generated automatically.
'''
    test_command = " ".join(
        shlex.quote(item) for item in candidate.get("tests", [])
    )
    test_script = f'''#!/bin/bash
set -euo pipefail

mkdir -p /logs/verifier
if [ ! -f /tests/test_feature.py ]; then
  echo "Manual step required: add /tests/test_feature.py before Harbor validation." >&2
  echo 0 > /logs/verifier/reward.txt
  exit 2
fi

cp /tests/test_feature.py /app/tests/test_feature.py
cd /app

set +e
pytest -q tests/test_feature.py {test_command} -rA
status=$?
set -e

if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

exit "$status"
'''
    solve_script = '''#!/bin/bash
set -euo pipefail

if [ ! -s /solution/reference.patch ]; then
  echo "Manual step required: implement the feature and create reference.patch." >&2
  exit 2
fi

cd /app
git apply --check /solution/reference.patch
git apply /solution/reference.patch
'''
    readme = f'''# benchmarkforge/{task_id}

Scaffold for the candidate **{candidate["title"]}**.

This is not a Harbor-validated task. Novelty/scope review, feature tests, the
implementation, and `solution/reference.patch` require manual work. The
factory does not generate or claim those artifacts.

See `validation-evidence.json` for automated evidence and outstanding steps.
Once the task is completed manually, run Harbor 0.25.0 lint, NOP, and Oracle
from this directory in that order.
'''
    package_dir.mkdir()
    (package_dir / "environment").mkdir()
    (package_dir / "solution").mkdir()
    (package_dir / "tests").mkdir()

    _write(package_dir / "task.toml", _task_config(
        task_id, candidate, analysis, repository_name
    ))
    _write(package_dir / "instruction.md", instruction)
    _write(
        package_dir / "environment" / "Dockerfile",
        _environment_dockerfile(repository_url, analysis["git"]["commit"]),
    )
    _write(package_dir / "solution" / "solve.sh", solve_script)
    _write(package_dir / "tests" / "test.sh", test_script)
    _write(package_dir / "fail_to_pass.json", _json_text(["tests/test_feature.py"]))
    _write(package_dir / "pass_to_pass.json", _json_text(candidate["tests"]))
    _write(package_dir / "README.md", readme)
    _write(
        package_dir / "candidate.json",
        _json_text(selected_candidate),
    )
    _write(
        package_dir / "candidate-definitions.json",
        _json_text(candidates_report),
    )
    _write(
        package_dir / "repository-analysis.json",
        _json_text(analysis),
    )
    _write(
        package_dir / "test-links.json",
        _json_text(test_links),
    )

    generated_files = sorted(
        path.relative_to(package_dir).as_posix()
        for path in package_dir.rglob("*")
        if path.is_file()
    )
    evidence = {
        "workflow": "BenchmarkForge local repository factory",
        "repository": {
            "path": str(repo_root),
            "name": analysis["project_name"],
            "version": analysis["project_version"],
            "commit": analysis["git"]["commit"],
            "working_tree_clean": analysis["git"]["working_tree_clean"],
            "source_file_count": analysis["source_file_count"],
            "test_file_count": analysis["test_file_count"],
        },
        "automated_steps": [
            "Read project metadata and Git revision.",
            "Enumerate and syntax-check Python source files.",
            "Enumerate test files and create AST-based source/test links.",
            "Enrich curated or supplied candidate definitions with local evidence.",
            "Run structural uniqueness and feature-scope checks.",
            "Create a Harbor 0.25.0 package scaffold pinned to the repository commit.",
        ],
        "manual_steps": [
            "Confirm feature novelty and user value.",
            "Approve concrete feature scope and acceptance criteria.",
            "Author focused feature tests and update fail_to_pass.json.",
            "Implement the feature and generate solution/reference.patch.",
            "Run Harbor lint, NOP, and Oracle after implementation is complete.",
        ],
        "candidate_validation": validation_report,
        "selected_candidate_id": candidate["id"],
        "package": {
            "task_id": task_id,
            "path": str(package_dir),
            "status": "scaffolded_manual_work_required",
            "repository_url_available": repository_url is not None,
            "files_generated": generated_files + ["validation-evidence.json"],
        },
        "reference_patch_generated": False,
        "feature_tests_generated": False,
        "harbor_validation": {
            "lint": "not_run",
            "nop": "not_run",
            "oracle": "not_run",
            "reason": "Manual feature tests and implementation are not present.",
        },
        "limitations": [
            "Candidate uniqueness uses lexical comparisons and needs human review.",
            "AST source/test links are evidence, not proof of runtime coverage.",
            "A generated scaffold is not a validated Harbor task.",
        ],
    }
    _write(package_dir / "validation-evidence.json", _json_text(evidence))
    return package_dir
