from __future__ import annotations

from pathlib import Path


REQUIRED_DM_PATHS = [
    "dm",
    "dm/master",
    "dm/worker",
    "dm/openapi",
    "cmd/dm-master",
    "cmd/dm-worker",
    "cmd/dm-ctl",
    "README_DM.md",
]


def check_tiflow_root(root: Path) -> dict[str, object]:
    expanded = root.expanduser()
    checks = {
        relative: (expanded / relative).exists()
        for relative in REQUIRED_DM_PATHS
    }
    return {
        "root": str(expanded),
        "ok": all(checks.values()),
        "checks": checks,
    }
