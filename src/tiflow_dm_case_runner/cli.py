from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .runner import ScenarioRunner, load_scenario
from .tiflow import check_tiflow_root
from .transport import LiveTransport, MockTransport


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tiflow-dm-case-runner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="run a scenario")
    run_parser.add_argument("scenario", type=Path)
    run_parser.add_argument("--mode", choices=["mock", "live"], default="mock")
    run_parser.add_argument("--max-steps", type=int, default=None)
    run_parser.add_argument("--report", type=Path, default=Path("reports/last-run.json"))

    list_parser = subparsers.add_parser("list", help="list scenario steps")
    list_parser.add_argument("scenario", type=Path)

    doctor_parser = subparsers.add_parser("doctor", help="check local TiFlow DM source")
    doctor_parser.add_argument("--tiflow-root", type=Path, default=Path.home() / "code" / "tiflow")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "doctor":
        result = check_tiflow_root(args.tiflow_root)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["ok"] else 1

    scenario = load_scenario(args.scenario)

    if args.command == "list":
        for step in scenario.steps:
            print(f"{step.order}: {step.operation_id} [{step.name or step.stage or 'unnamed'}]")
        return 0

    if args.command == "run":
        transport = MockTransport() if args.mode == "mock" else LiveTransport.from_env(scenario.context)
        result = ScenarioRunner(scenario, transport).run(max_steps=args.max_steps)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result.to_dict(), indent=2, sort_keys=True) + "\n")
        print(json.dumps(result.summary(), indent=2, sort_keys=True))
        return 0 if result.ok else 1

    print(f"unknown command: {args.command}", file=sys.stderr)
    return 2
