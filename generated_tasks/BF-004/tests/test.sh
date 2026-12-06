#!/bin/bash
set +e

mkdir -p /logs/verifier
cp /tests/test_bf004_command_aliases.py /app/tests/test_bf004_command_aliases.py
cd /app

pytest -q \
  tests/test_bf004_command_aliases.py \
  tests/test_commands.py \
  tests/test_shell_completion.py \
  -rA

status=$?
if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

exit "$status"
