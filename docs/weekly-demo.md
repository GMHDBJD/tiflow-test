# Weekly Demo Notes

## Scope

The repository provides a local smoke runner for the first APITestGen DM
scenario step, using the TiFlow DM checkout at `~/code/tiflow` as the source
reference.

## Demo flow

```bash
make doctor
make smoke
make test
```

## Current result

- `TidbService_CreateTidb` is represented as the first runnable scenario step.
- The local runner renders APITestGen-style placeholders before execution.
- Mock mode returns a deterministic TiDB cluster id and validates the expected
  status code.
- The generated report is written under `reports/`.

## Next integration step

Wire the `live` transport to a real TiDB Cloud environment by providing
`TIDB_CLOUD_TOKEN`, `TIDB_CLOUD_HOST`, and environment-specific fixture values.
