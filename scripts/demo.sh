#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
click_repo="${1:-/home/nidhibhagat/projects/click-repo}"

cd "$project_root"
echo "1. Analyze Click and scaffold the next candidate package."
PYTHONPATH="$project_root/src" uvx --python 3.12 --from . python -m benchmarkforge.cli run "$click_repo" \
  --output-root reports/factory-demo \
  --history-root generated_tasks

echo
echo "2. Review candidate.json, candidate-definitions.json, and validation-evidence.json."
echo "3. Manually approve novelty/scope, write feature tests, implement the feature,"
echo "   and create solution/reference.patch. The factory does not do these steps."
echo "4. From the completed package directory, run Harbor 0.25.0 lint, NOP, then Oracle:"
echo "   uvx --from 'harbor==0.25.0' harbor lint ."
echo "   uvx --from 'harbor==0.25.0' harbor run --path . --agent nop --jobs-dir jobs/nop --job-name BF-NNN-nop"
echo "   uvx --from 'harbor==0.25.0' harbor run --path . --agent oracle --jobs-dir jobs/oracle --job-name BF-NNN-oracle"
echo "   NOP must finish before Oracle. Preserve and inspect both result.json files."
