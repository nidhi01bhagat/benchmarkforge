from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Any

_STOP_WORDS = {
    "a",
    "add",
    "an",
    "and",
    "as",
    "click",
    "for",
    "in",
    "new",
    "of",
    "on",
    "opt",
    "the",
    "to",
    "with",
}


def _feature_words(value: str) -> set[str]:
    words = {
        word
        for word in re.findall(r"[a-z0-9]+", value.lower())
        if word not in _STOP_WORDS and not word.isdigit()
    }

    return {
        word[:-3] + "y"
        if word.endswith("ies") and len(word) > 4
        else word[:-1]
        if word.endswith("s") and not word.endswith("ss") and len(word) > 3
        else word
        for word in words
    }


def _likely_same_feature(first: str, second: str) -> bool:
    first_words = _feature_words(first)
    second_words = _feature_words(second)

    if first_words == second_words:
        return True

    if not first_words or not second_words:
        return False

    overlap = len(first_words & second_words)
    return overlap >= 2 and overlap / min(len(first_words), len(second_words)) >= 0.8


def _existing_tasks(history_root: Path) -> list[dict[str, str]]:
    tasks: list[dict[str, str]] = []

    if not history_root.is_dir():
        return tasks

    for package_dir in sorted(history_root.glob("BF-*")):
        task_file = package_dir / "task.toml"

        if not task_file.is_file():
            continue

        with task_file.open("rb") as file:
            task_data = tomllib.load(file)

        task = task_data.get("task", {})
        title = ""
        instruction = package_dir / "instruction.md"

        if instruction.is_file():
            for line in instruction.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break

        tasks.append(
            {
                "id": package_dir.name,
                "title": title,
                "description": str(task.get("description", "")),
            }
        )

    return tasks


def _scope_is_feature_development(candidate: dict[str, Any]) -> bool:
    scope = candidate.get("scope")

    if scope not in {"feature", "feature-development", "feature_development"}:
        return False

    text = f'{candidate.get("title", "")} {candidate.get("proposal", "")}'.lower()
    excluded_scopes = (
        "documentation only",
        "docs only",
        "test-only",
        "test only",
        "refactor-only",
        "refactor only",
        "benchmark-only",
        "benchmark only",
    )
    return not any(scope_text in text for scope_text in excluded_scopes)


def validate_candidates(
    candidates: list[dict[str, Any]], history_root: str | Path
) -> dict[str, Any]:
    """Run structural uniqueness and feature-scope checks on candidates."""
    history = _existing_tasks(Path(history_root).resolve())
    seen_ids: set[str] = set()
    seen_titles: list[str] = []
    validated = []

    for candidate in candidates:
        candidate_id = str(candidate.get("id", ""))
        title = str(candidate.get("title", ""))
        history_id = candidate_id.upper()
        duplicate_id = any(task["id"].upper() == history_id for task in history)
        duplicate_tasks = [
            task
            for task in history
            if task["id"].upper() == history_id
            or _likely_same_feature(title, task["title"])
            or _likely_same_feature(title, task["description"])
        ]
        duplicate_candidates = [
            previous
            for previous in seen_titles
            if _likely_same_feature(title, previous)
        ]

        source_evidence = candidate.get("source_evidence", [])
        test_evidence = candidate.get("test_evidence", [])
        checks = {
            "unique_candidate_id": bool(candidate_id)
            and candidate_id not in seen_ids
            and not duplicate_id,
            "unique_feature": not duplicate_tasks and not duplicate_candidates,
            "title_and_proposal_present": bool(title and candidate.get("proposal")),
            "source_files_and_symbols_exist": bool(source_evidence)
            and all(
                item.get("exists") and item.get("symbol_exists")
                for item in source_evidence
            ),
            "test_files_exist": bool(test_evidence)
            and all(item.get("exists") for item in test_evidence),
            "tests_link_to_candidate_sources": any(
                item.get("links_candidate_source") for item in test_evidence
            ),
            "feature_development_scope": _scope_is_feature_development(candidate),
        }
        failed_checks = [name for name, passed in checks.items() if not passed]

        validated.append(
            {
                **candidate,
                "validation": {
                    "checks": checks,
                    "failed_checks": failed_checks,
                    "eligible_for_scaffold": not failed_checks,
                    "manual_review_required": True,
                    "duplicate_tasks": [task["id"] for task in duplicate_tasks],
                },
            }
        )

        if candidate_id:
            seen_ids.add(candidate_id)
        if title:
            seen_titles.append(title)

    return {
        "candidate_count": len(validated),
        "eligible_count": sum(
            candidate["validation"]["eligible_for_scaffold"]
            for candidate in validated
        ),
        "existing_task_count": len(history),
        "candidates": validated,
        "limitations": [
            "Lexical uniqueness checks are heuristic and require manual review.",
            "Feature scope checks are structural, not semantic approval.",
            "Candidates remain unapproved until a human confirms novelty and scope.",
        ],
    }
