from __future__ import annotations

import unittest
from pathlib import Path

from tiflow_dm_case_runner.runner import ScenarioRunner, load_scenario
from tiflow_dm_case_runner.transport import MockTransport


ROOT = Path(__file__).resolve().parents[1]


class RunnerTest(unittest.TestCase):
    def test_first_step_smoke(self) -> None:
        scenario = load_scenario(ROOT / "scenarios" / "ng_console_cluster_dm_first.yaml")
        result = ScenarioRunner(scenario, MockTransport()).run(max_steps=1)

        self.assertTrue(result.ok)
        self.assertEqual(result.steps[0].operation_id, "TidbService_CreateTidb")
        self.assertEqual(result.placeholders["cluster_1"], "mock-tidb-0001")


if __name__ == "__main__":
    unittest.main()
