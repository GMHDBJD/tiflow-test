#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="${ROOT_DIR}/src${PYTHONPATH:+:${PYTHONPATH}}"

python3 -m tiflow_dm_case_runner run \
  "${ROOT_DIR}/scenarios/ng_console_cluster_dm_first.yaml" \
  --mode mock \
  --max-steps 1 \
  --report "${ROOT_DIR}/reports/first-case.json"
