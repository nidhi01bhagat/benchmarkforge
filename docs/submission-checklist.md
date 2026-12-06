# BenchmarkForge submission preflight

**Preflight result:** Required files and evidence are present and checked.
Submission sign-off remains conditional on the outstanding items below.

## Completed checks

- [x] Reviewed the root README, final validation summary, and demo script.
- [x] Verified local Markdown links and documented CLI entry points.
- [x] Confirmed `uvx`, `uv`, Git, Python 3.12 via uv, and the Click checkout are available.
- [x] Confirmed Harbor 0.25.0 can be resolved and its CLI help runs.
- [x] Confirmed BF-003 through BF-007 each contain `task.toml`, `instruction.md`,
  `environment/Dockerfile`, `solution/reference.patch`, `solution/solve.sh`,
  `tests/test.sh`, a feature test, `fail_to_pass.json`, `pass_to_pass.json`,
  and `README.md`.
- [x] Confirmed every sample task is pinned to
  `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.
- [x] Verified all ten reported job-level `result.json` files and all ten
  referenced trial-level `result.json` files exist and agree with the final
  report rewards and completed/error status.
- [x] Verified reported verifier test counts against preserved verifier stdout.
- [x] Ran `scripts/demo.sh` with the Click checkout. It created
  `reports/factory-demo/BF-009`, with five candidates, two structurally
  eligible candidates, and explicit manual-work/validation status.
- [x] Compared sample package file hashes before and after the demo. No
  BF-003–BF-007 files changed, including reference patches and Harbor results.
- [x] Scanned for common credential patterns; no matches were found.
- [x] Checked for temporary files and removed the exact Python and pytest
  cache directories found during preflight. No temporary/cache paths remain.

## Outstanding items

- [ ] **Harbor lint is not clean.** Each of BF-003 through BF-007 has an
  unresolved `[shared-verifier]` warning and `harbor lint` exits 1:
  `Verifier shares the agent sandbox; set verifier.environment_mode = "separate", including shared step overrides.`
- [ ] **BF-009 is only a generated scaffold.** Candidate novelty/scope review,
  feature tests, implementation, and `solution/reference.patch` remain manual;
  Harbor lint/NOP/Oracle have not been run on it.
- [ ] The sample tasks are manually implemented examples, not automated
  factory outputs. Keep that distinction in submission materials.

The script and documented CLI commands now invoke the local module through
`PYTHONPATH=src` to avoid a stale cached `uvx` console entry point in this
environment.

## Key submission paths

- `README.md`
- `reports/final-validation-summary.json`
- `reports/final-validation-summary.md`
- `scripts/demo.sh`
- `generated_tasks/BF-003` through `generated_tasks/BF-007`
- `reports/factory-demo/BF-008` and `reports/factory-demo/BF-009`
