#!/bin/bash
set -euo pipefail

if [ ! -s /solution/reference.patch ]; then
  echo "Manual step required: implement the feature and create reference.patch." >&2
  exit 2
fi

cd /app
git apply --check /solution/reference.patch
git apply /solution/reference.patch
