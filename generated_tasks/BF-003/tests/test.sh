#!/bin/bash
set +e

mkdir -p /logs/verifier
cp /tests/test_bf003_completion_diagnostics.py /app/tests/test_bf003_completion_diagnostics.py
cd /app

pytest -q \
  tests/test_bf003_completion_diagnostics.py \
  tests/test_shell_completion.py \
  tests/test_options.py \
  tests/test_context.py \
  -rA

status=$?
if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

exit "$status"
