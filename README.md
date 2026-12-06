# BenchmarkForge

BenchmarkForge analyzes a local Python repository, discovers evidence-backed
feature candidates, validates them structurally, and creates a Harbor 0.25.0
task-package scaffold. Candidate novelty and feature scope still require human
review. A scaffold is not an implemented or validated task.

## Installation

Requirements: Python 3.12+, Git, and [uv](https://docs.astral.sh/uv/).

Run the CLI without a persistent installation:

```bash
PYTHONPATH=src uvx --python 3.12 --from . python -m benchmarkforge.cli --help
```

For a local development installation with the test dependency:

```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python -e '.[dev]'
```

## CLI usage

Analyze a local checkout, compare candidates with existing task packages, and
create a scaffold:

```bash
PYTHONPATH=src uvx --python 3.12 --from . python -m benchmarkforge.cli run /path/to/local/repository \
  --output-root reports/factory-demo \
  --history-root generated_tasks
```

The CLI also accepts an optional JSON candidate file and candidate ID:

```bash
PYTHONPATH=src uvx --python 3.12 --from . python -m benchmarkforge.cli run /path/to/local/repository \
  --candidate-file ./candidate-definitions.json \
  --candidate-id FEATURE-01 \
  --output-root reports/factory-demo \
  --history-root generated_tasks
```

Candidate JSON can be a list or an object containing a `candidates` list. Each
definition needs an `id`, `title`, `area`, `scope`, `proposal`, repository-
relative `source` references (`path:symbol`), and repository-relative `tests`.
The built-in catalogue is curated for Click; use a supplied file for other
repositories.

## Architecture

- `repository/analyzer.py` reads Git and project metadata and inventories
  Python source and test files.
- `repository/test_linker.py` links test files to source symbols using AST
  evidence.
- `discovery/candidates.py` enriches curated or supplied candidate definitions
  with source-symbol and test-link evidence.
- `validation/candidates.py` checks structural feature scope, evidence, and
  lexical uniqueness against existing tasks and peer candidates.
- `harbor/generator.py` writes a Harbor-shaped package and a
  `validation-evidence.json` report. It deliberately does not author feature
  tests or an implementation patch.
- `cli.py` connects these stages and exposes the `benchmarkforge run` command.

## Factory workflow

1. Analyze the local repository metadata, Git revision, source files, and
   tests.
2. Discover curated or user-supplied feature candidate definitions.
3. Add AST-based source and test evidence.
4. Check required fields, source/test existence, candidate uniqueness, and
   feature-development scope.
5. Scaffold a Harbor task pinned to the analyzed repository commit.
6. Review candidate novelty and scope manually; define acceptance criteria,
   implement the feature, write tests, and create `solution/reference.patch`.
7. After completing those manual steps, run Harbor lint, NOP, then Oracle.

Automated checks are structural evidence only. They do not prove a feature is
novel, useful, or correctly implemented. Generated scripts explicitly stop
when the manual tests or reference patch are missing.

Run the durable demo:

```bash
scripts/demo.sh /path/to/click-repo
```

The recorded demo scaffold is [BF-008](reports/factory-demo/BF-008/README.md).
Its evidence and candidate definitions are available in
[validation-evidence.json](reports/factory-demo/BF-008/validation-evidence.json)
and
[candidate-definitions.json](reports/factory-demo/BF-008/candidate-definitions.json).

## Five sample tasks

BF-003 through BF-007 are manually developed sample tasks. Their feature
implementations, tests, and reference patches were prepared as task-specific
work; they are not generated implementations from the factory.

| Task | Feature | Package |
|---|---|---|
| BF-003 | Shell completion resolution diagnostics | [BF-003](generated_tasks/BF-003/README.md) |
| BF-004 | Declarative command aliases | [BF-004](generated_tasks/BF-004/README.md) |
| BF-005 | Composable parameter validation reports | [BF-005](generated_tasks/BF-005/README.md) |
| BF-006 | `click.Path(expand_user=True)` | [BF-006](generated_tasks/BF-006/README.md) |
| BF-007 | Configurable boolean spellings in `BoolParamType` | [BF-007](generated_tasks/BF-007/README.md) |

## Validation evidence

The final evidence summary is available as
[JSON](reports/final-validation-summary.json) and
[Markdown](reports/final-validation-summary.md). It was derived from the
preserved Harbor job `result.json`, trial `result.json`, and verifier
`test-stdout.txt` files for all five sample tasks.

All selected NOP/Oracle trials completed with zero job-level errors. NOP
rewards were 0.0 and Oracle rewards were 1.0 for each sample. Harbor 0.25.0
lint reported one unresolved `[shared-verifier]` warning per package and
returned exit status 1; lint did **not** pass.

The factory demo is separate evidence: it analyzed Click at
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, found five candidates and two
structurally eligible candidates, and created a scaffold. It did not generate
feature tests or a reference patch, and Harbor validation was not run.

## Current automation limitations

- Candidate uniqueness uses lexical heuristics and may miss semantic overlap.
- Scope checks are structural, not human approval.
- AST links indicate possible source/test relationships, not runtime coverage.
- The default catalogue is Click-specific; other repositories need supplied
  candidate definitions.
- The factory does not implement features, generate feature tests or reference
  patches, or run Harbor.
- The sample task packages retain the unresolved shared-verifier lint warning.

## Tests and checks

Run factory tests:

```bash
PYTHONPATH=src uvx --python 3.12 --from 'pytest>=8' pytest -q
```

Run Ruff and mypy:

```bash
uvx --python 3.12 --from ruff ruff check src/benchmarkforge tests/test_factory_workflow.py
uvx --python 3.12 --from mypy mypy src/benchmarkforge
```
