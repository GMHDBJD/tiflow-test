# TiFlow DM Scenario Smoke Runner

This repository contains a small local runner for the first TiDB Cloud DM
scenario step derived from:

- `/DATA/disk1/gmhdbjd/code/APITestGen/scenario_testcases/ng_console_cluster_dm.yaml`
- local DM source tree: `~/code/tiflow`

The default path is intentionally local and deterministic: `mock` mode exercises
scenario loading, placeholder substitution, response assertions, and saved
values without requiring a TiDB Cloud token or a deployed DM cluster.

## Quick start

```bash
make doctor
make smoke
make test
```

Expected smoke output ends with a passed first step and writes a JSON report to
`reports/first-case.json`.

## What is covered

- Scenario metadata compatible with the APITestGen shape.
- One HTTP test step: `TidbService_CreateTidb`.
- Request rendering with `{orgId}`, `{regionId}`, and `{cloud_provider}`.
- Mock transport for local verification.
- Optional live transport for future API probing.
- A lightweight doctor check against `~/code/tiflow` DM directories.

## Useful commands

Run only the first case in mock mode:

```bash
scripts/run_first_case.sh
```

Check the local TiFlow DM checkout:

```bash
scripts/doctor.sh
```

List the scenario steps:

```bash
PYTHONPATH=src python3 -m tiflow_dm_case_runner list scenarios/ng_console_cluster_dm_first.yaml
```

## Live mode

Live mode is present for follow-up integration work. It is not required for the
local smoke path.

```bash
export TIDB_CLOUD_TOKEN=...
export TIDB_CLOUD_HOST=us-west-2.env.shared.aws.tidbcloud.com
PYTHONPATH=src python3 -m tiflow_dm_case_runner run scenarios/ng_console_cluster_dm_first.yaml --mode live --max-steps 1
```

## Notes for weekly reporting

The current state is a runnable first-step smoke harness. It validates the
contract and runner behavior locally in mock mode, while leaving the live TiDB
Cloud transport isolated behind explicit credentials.
