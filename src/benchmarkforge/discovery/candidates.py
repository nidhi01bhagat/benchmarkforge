from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

from benchmarkforge.repository.analyzer import analyze_repository
from benchmarkforge.repository.test_linker import analyze_test_links

CANDIDATES = [
    {
        "id": "BF-001",
        "title": "Machine-readable CLI schema export",
        "area": "Command and parameter metadata",
        "scope": "feature-development",
        "proposal": (
            "Extend Click's existing metadata representation with a "
            "versioned, serializable CLI schema suitable for external tools."
        ),
        "source": [
            "src/click/core.py:Context.to_info_dict",
            "src/click/core.py:Command.to_info_dict",
            "src/click/types.py:ParamType.to_info_dict",
            "src/click/types.py:Choice.to_info_dict",
        ],
        "tests": [
            "tests/test_info_dict.py",
            "tests/test_options.py",
            "tests/test_commands.py",
        ],
        "novelty_check": (
            "Inspect existing info dictionaries and determine whether "
            "the proposed schema adds genuinely new behavior."
        ),
    },
    {
        "id": "BF-002",
        "title": "Structured command execution events",
        "area": "Command invocation lifecycle",
        "scope": "feature-development",
        "proposal": (
            "Explore an opt-in event interface for observing command "
            "execution stages and their outcomes."
        ),
        "source": [
            "src/click/core.py:Command.invoke",
            "src/click/core.py:Command.main",
            "src/click/core.py:Context.invoke",
        ],
        "tests": [
            "tests/test_commands.py",
            "tests/test_context.py",
        ],
        "novelty_check": (
            "Check existing callbacks and context lifecycle behavior "
            "to avoid duplicating them."
        ),
    },
    {
        "id": "BF-003",
        "title": "Shell completion diagnostics",
        "area": "Shell completion",
        "scope": "feature-development",
        "proposal": (
            "Explore an opt-in diagnostic interface explaining why a "
            "completion candidate was included or excluded."
        ),
        "source": [
            "src/click/shell_completion.py:ShellComplete.get_completions",
            "src/click/shell_completion.py:ShellComplete.format_completion",
            "src/click/types.py:ParamType.shell_complete",
        ],
        "tests": [
            "tests/test_shell_completion.py",
            "tests/test_types/test_Choice.py",
            "tests/test_types/test_Path.py",
        ],
        "novelty_check": (
            "Check whether existing completion item metadata already "
            "provides the proposed diagnostic information."
        ),
    },
    {
        "id": "BF-004",
        "title": "Parameter provenance reporting",
        "area": "Parameter source tracking",
        "scope": "feature-development",
        "proposal": (
            "Explore a structured reporting interface that explains "
            "how effective parameter values were resolved, including "
            "their source and applicable defaults."
        ),
        "source": [
            "src/click/core.py:Context.set_parameter_source",
            "src/click/core.py:Context.get_parameter_source",
            "src/click/core.py:Parameter.consume_value",
        ],
        "tests": [
            "tests/test_context.py",
            "tests/test_options.py",
        ],
        "novelty_check": (
            "Check ParameterSource and existing info dictionaries "
            "for overlap before defining new behavior."
        ),
    },
    {
        "id": "BF-005",
        "title": "Composable parameter validation reports",
        "area": "Parameter type conversion",
        "scope": "feature-development",
        "proposal": (
            "Explore an opt-in structured validation result for "
            "parameter conversion, preserving normal Click errors "
            "while exposing machine-readable validation details."
        ),
        "source": [
            "src/click/types.py:ParamType.convert",
            "src/click/types.py:ParamType.fail",
            "src/click/core.py:Parameter.process_value",
        ],
        "tests": [
            "tests/test_types",
            "tests/test_options.py",
            "tests/test_arguments.py",
        ],
        "novelty_check": (
            "Check existing BadParameter exceptions and custom "
            "parameter types for equivalent functionality."
        ),
    },
]


def _source_symbol_exists(source_path: Path, reference: str) -> bool:
    symbol = reference.rsplit(".", 1)[-1]
    try:
        tree = ast.parse(source_path.read_text(encoding="utf-8"))
    except SyntaxError:
        return False

    return any(
        isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == symbol
        for node in ast.walk(tree)
    )


def _repository_file(root: Path, reference: str) -> Path | None:
    relative_path = Path(reference)

    if relative_path.is_absolute() or ".." in relative_path.parts:
        return None

    resolved = (root / relative_path).resolve()

    try:
        resolved.relative_to(root)
    except ValueError:
        return None

    return resolved


def generate_candidates(
    repository_root: str | Path,
    candidate_definitions: list[dict[str, Any]] | None = None,
    *,
    analysis: dict[str, Any] | None = None,
    test_links: dict[str, Any] | None = None,
) -> dict[str, Any]:
    root = Path(repository_root).resolve()
    analysis = analysis or analyze_repository(root)
    test_links = test_links or analyze_test_links(root)
    candidate_definitions = CANDIDATES if candidate_definitions is None else candidate_definitions

    symbols_by_test = test_links["links"]
    results = []

    for candidate_index, candidate in enumerate(candidate_definitions, start=1):
        for field in ("id", "title", "area", "proposal", "scope"):
            if not isinstance(candidate.get(field), str) or not candidate[field].strip():
                raise ValueError(
                    f"Candidate {candidate_index} requires a non-empty {field!r}."
                )

        for field in ("source", "tests"):
            values = candidate.get(field)
            if not isinstance(values, list) or not values or not all(
                isinstance(value, str) and value for value in values
            ):
                raise ValueError(
                    f"Candidate {candidate_index} requires a non-empty {field!r} list."
                )

        source_evidence = []
        test_evidence = []
        source_paths = set()

        for reference in candidate["source"]:
            relative = reference.split(":", 1)[0]
            source_file = _repository_file(root, relative)
            symbol = reference.split(":", 1)[1] if ":" in reference else None
            symbol_exists = (
                source_file is not None
                and source_file.is_file()
                and symbol is not None
                and _source_symbol_exists(source_file, symbol)
            )
            source_paths.add(relative)

            source_evidence.append({
                "reference": reference,
                "exists": source_file is not None and source_file.is_file(),
                "symbol_exists": symbol_exists,
            })

        for reference in candidate["tests"]:
            test_path = _repository_file(root, reference)
            if test_path is not None and test_path.is_dir():
                linked_reports = [
                    link_data
                    for test_file, link_data in symbols_by_test.items()
                    if test_file.startswith(f"{reference.rstrip('/')}/")
                ]
            else:
                linked_reports = [symbols_by_test.get(reference, {})]

            linked_source_files = {
                item["source_file"]
                for link_data in linked_reports
                for item in link_data.get("matched_source_symbols", [])
            }

            test_evidence.append({
                "reference": reference,
                "exists": test_path is not None
                and (test_path.is_file() or test_path.is_dir()),
                "linked_test_file_count": len(linked_reports),
                "linked_source_files": sorted(linked_source_files),
                "links_candidate_source": bool(source_paths & linked_source_files),
            })

        results.append({
            **candidate,
            "source_evidence": source_evidence,
            "test_evidence": test_evidence,
            "review_status": "requires_manual_novelty_review",
            "manual_review_required": True,
        })

    return {
        "repository": analysis["project_name"],
        "release": analysis["project_version"],
        "base_commit": analysis["git"]["commit"],
        "candidate_count": len(results),
        "candidates": results,
        "limitations": [
            "Candidates are hypotheses, not confirmed feature gaps.",
            "AST and file evidence do not establish feature novelty.",
            "Existing behavior must be inspected before task approval.",
            "Human review is required before implementation and Harbor validation.",
        ],
    }
