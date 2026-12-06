#!/bin/bash
set +e

mkdir -p /logs/verifier
cp /tests/test_bf005_validation_report.py /app/tests/test_bf005_validation_report.py
cd /app

pytest -q \
  tests/test_bf005_validation_report.py \
  tests/test_options.py \
  tests/test_arguments.py \
  tests/test_types/test_ParamType.py \
  -rA

status=$?
if [ "$status" -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

exit "$status"
