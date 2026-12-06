from __future__ import annotations

import ast
import json
import tomllib
from pathlib import Path


def collect_source_symbols(source_root: Path) -> dict[str, dict]:
    symbols = {}

    for path in sorted(source_root.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue

        tree = ast.parse(path.read_text(encoding="utf-8"))
        relative_path = path.relative_to(source_root.parent).as_posix()

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                symbols[node.name] = {
                    "source_file": relative_path,
                    "line": node.lineno,
                    "kind": type(node).__name__,
                }

    return symbols


def analyze_test_links(repository_path: str | Path) -> dict:
    root = Path(repository_path).resolve()
    source_root = root / "src"
    test_root = root / "tests"

    if not source_root.is_dir() or not test_root.is_dir():
        raise ValueError("Expected src and tests directories")

    symbols = collect_source_symbols(source_root)
    with (root / "pyproject.toml").open("rb") as file:
        project = tomllib.load(file).get("project", {})

    project_name = project.get("name", root.name)
    source_modules = {
        path.name
        for path in source_root.iterdir()
        if path.is_dir() and path.name != "__pycache__"
    }
    source_modules.update(
        path.stem for path in source_root.glob("*.py") if path.name != "__init__.py"
    )
    results = {}

    for test_path in sorted(test_root.rglob("test_*.py")):
        if "__pycache__" in test_path.parts:
            continue

        tree = ast.parse(test_path.read_text(encoding="utf-8"))

        imported_modules = set()
        imported_symbols = set()
        referenced_names = set()
        test_functions = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                if node.module.split(".", 1)[0] in source_modules:
                    imported_modules.add(node.module)

                for alias in node.names:
                    imported_symbols.add(alias.name)

            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".", 1)[0] in source_modules:
                        imported_modules.add(alias.name)

            elif isinstance(node, ast.Name):
                referenced_names.add(node.id)

            elif isinstance(node, ast.Attribute):
                referenced_names.add(node.attr)

            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith(
                "test_"
            ):
                test_functions.append(node.name)

        matched_symbols = sorted(
            imported_symbols.intersection(symbols)
            | referenced_names.intersection(symbols)
        )

        results[test_path.relative_to(root).as_posix()] = {
            "test_count": len(test_functions),
            "test_functions": test_functions,
            "imported_click_modules": sorted(imported_modules),
            "matched_source_symbols": [
                {
                    "name": name,
                    **symbols[name],
                }
                for name in matched_symbols
            ],
            "link_method": "AST imports and identifier references",
        }

    return {
        "repository": project_name,
        "source_symbol_count": len(symbols),
        "test_file_count": len(results),
        "linked_test_file_count": sum(
            bool(item["matched_source_symbols"])
            for item in results.values()
        ),
        "links": results,
        "limitations": [
            "Static AST matching does not prove runtime execution.",
            "Dynamic imports and indirect calls may not be detected.",
            "Matching names can produce false positives.",
            "This report is not a code coverage measurement.",
        ],
    }


if __name__ == "__main__":
    report = analyze_test_links("../click-repo")

    output = Path("reports/click-source-test-links.json")
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("Source symbols:", report["source_symbol_count"])
    print("Test files:", report["test_file_count"])
    print("Test files with symbol links:", report["linked_test_file_count"])
    print("Saved:", output)
