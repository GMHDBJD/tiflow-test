#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="${ROOT_DIR}/src${PYTHONPATH:+:${PYTHONPATH}}"

python3 -m tiflow_dm_case_runner doctor --tiflow-root "${TIFLOW_ROOT:-${HOME}/code/tiflow}"
