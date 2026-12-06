#!/bin/bash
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
pytest -q tests/test_feature.py tests/test_info_dict.py tests/test_options.py tests/test_commands.py -rA
status=$?
set -e

if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

exit "$status"
