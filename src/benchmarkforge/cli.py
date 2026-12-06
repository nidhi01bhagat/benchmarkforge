from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from benchmarkforge.discovery.candidates import CANDIDATES, generate_candidates
from benchmarkforge.harbor.generator import generate_harbor_scaffold
from benchmarkforge.repository.analyzer import analyze_repository
from benchmarkforge.repository.test_linker import analyze_test_links
from benchmarkforge.validation.candidates import validate_candidates

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_candidate_file(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as file:
        data = json.load(file)

    candidates = data.get("candidates") if isinstance(data, dict) else data

    if not isinstance(candidates, list) or not all(
        isinstance(candidate, dict) for candidate in candidates
    ):
        raise ValueError("Candidate file must contain a list of candidate objects.")

    return candidates


def run_factory(
    repository_path: str | Path,
    *,
    output_root: str | Path = PROJECT_ROOT / "generated_tasks",
    history_root: str | Path = PROJECT_ROOT / "generated_tasks",
    candidate_file: str | Path | None = None,
    candidate_id: str | None = None,
) -> dict[str, Any]:
    """Run the automated analysis, candidate checks, and package scaffold."""
    repository_path = Path(repository_path).resolve()
    analysis = analyze_repository(repository_path)
    test_links = analyze_test_links(repository_path)

    if candidate_file is None:
        definitions = CANDIDATES
    else:
        definitions = _load_candidate_file(Path(candidate_file).resolve())

    discovery_report = generate_candidates(
        repository_path,
        definitions,
        analysis=analysis,
        test_links=test_links,
    )
    validation_report = validate_candidates(
        discovery_report["candidates"], history_root
    )
    discovery_report["candidates"] = validation_report["candidates"]
    discovery_report["validation_summary"] = {
        "candidate_count": validation_report["candidate_count"],
        "eligible_count": validation_report["eligible_count"],
        "existing_task_count": validation_report["existing_task_count"],
        "limitations": validation_report["limitations"],
    }

    eligible = [
        candidate
        for candidate in validation_report["candidates"]
        if candidate["validation"]["eligible_for_scaffold"]
    ]

    if candidate_id is not None:
        selected = next(
            (item for item in validation_report["candidates"] if item["id"] == candidate_id),
            None,
        )
        if selected is None:
            raise ValueError(f"Unknown candidate id: {candidate_id}")
        if not selected["validation"]["eligible_for_scaffold"]:
            reasons = ", ".join(selected["validation"]["failed_checks"])
            raise ValueError(f"Candidate {candidate_id} is not eligible: {reasons}")
    elif eligible:
        selected = eligible[0]
    else:
        raise ValueError(
            "No candidates passed automated uniqueness, evidence, and scope checks."
        )

    package_path = generate_harbor_scaffold(
        repository_path=repository_path,
        analysis=analysis,
        test_links=test_links,
        candidates_report=discovery_report,
        validation_report=validation_report,
        selected_candidate=selected,
        output_root=output_root,
        history_root=history_root,
    )

    return {
        "repository": analysis,
        "test_links": test_links,
        "candidates": discovery_report,
        "validation": validation_report,
        "selected_candidate": selected,
        "package_path": package_path,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="benchmarkforge",
        description="Analyze a local Python repository and scaffold a Harbor task.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser(
        "run", help="analyze a repository and scaffold the next Harbor task"
    )
    run_parser.add_argument("repository", type=Path, help="local Git repository path")
    run_parser.add_argument(
        "--output-root",
        type=Path,
        default=PROJECT_ROOT / "generated_tasks",
        help="directory in which to create a new BF-NNN package",
    )
    run_parser.add_argument(
        "--history-root",
        type=Path,
        default=PROJECT_ROOT / "generated_tasks",
        help="existing task packages used for ID and duplicate checks",
    )
    run_parser.add_argument(
        "--candidate-file",
        type=Path,
        help="JSON file containing candidate definitions; defaults to the curated catalog",
    )
    run_parser.add_argument(
        "--candidate-id",
        help="candidate id to scaffold; defaults to the first eligible candidate",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        result = run_factory(
            args.repository,
            output_root=args.output_root,
            history_root=args.history_root,
            candidate_file=args.candidate_file,
            candidate_id=args.candidate_id,
        )
    except (FileNotFoundError, FileExistsError, ValueError) as error:
        parser.error(str(error))

    candidate = result["selected_candidate"]
    print(f'Repository: {result["repository"]["project_name"]}')
    print(
        f'Candidates: {result["candidates"]["candidate_count"]}; '
        f'eligible: {result["validation"]["eligible_count"]}'
    )
    print(f'Selected: {candidate["id"]} - {candidate["title"]}')
    print(f'Created scaffold: {result["package_path"]}')
    print("Manual review, feature tests, implementation, and reference patch required.")
    print("Harbor validation was not run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
