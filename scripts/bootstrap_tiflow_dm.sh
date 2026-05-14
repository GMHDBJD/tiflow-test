#!/usr/bin/env bash
set -euo pipefail

TIFLOW_ROOT="${TIFLOW_ROOT:-${HOME}/code/tiflow}"

if [[ ! -d "${TIFLOW_ROOT}/dm" ]]; then
  echo "missing TiFlow DM source at ${TIFLOW_ROOT}/dm" >&2
  exit 1
fi

echo "TiFlow DM source found: ${TIFLOW_ROOT}/dm"
echo "Key local build targets from TiFlow:"
echo "  make dm-master"
echo "  make dm-worker"
echo "  make dmctl"
echo
echo "This repository's local smoke path uses mock mode:"
echo "  make smoke"
