#!/bin/bash
set -euo pipefail

mkdir -p /logs/verifier
cp /tests/test_bf007_custom_bool_states.py /app/tests/test_bf007_custom_bool_states.py
cd /app

set +e
pytest -q \
  tests/test_bf007_custom_bool_states.py \
  tests/test_basic.py \
  tests/test_options.py \
  tests/test_info_dict.py \
  -rA
status=$?
set -e

if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

exit "$status"
