from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Step:
    operation_id: str
    request: dict[str, Any]
    expect: dict[str, Any]
    save: dict[str, Any] | None
    order: int
    request_type: str = "http"
    description: str = ""
    name: str = ""
    stage: str = ""


@dataclass(frozen=True)
class Scenario:
    name: str
    description: str
    context: dict[str, Any]
    fixtures: dict[str, Any]
    steps: list[Step] = field(default_factory=list)


@dataclass(frozen=True)
class RenderedRequest:
    operation_id: str
    method: str
    path: str
    headers: dict[str, str]
    query_params: dict[str, Any]
    body: dict[str, Any]


@dataclass(frozen=True)
class Response:
    status_code: int
    body: dict[str, Any]


@dataclass
class StepResult:
    operation_id: str
    ok: bool
    status_code: int
    expected_status_code: int
    saved: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "operation_id": self.operation_id,
            "ok": self.ok,
            "status_code": self.status_code,
            "expected_status_code": self.expected_status_code,
            "saved": self.saved,
            "error": self.error,
        }


@dataclass
class RunResult:
    scenario: str
    ok: bool
    placeholders: dict[str, Any]
    steps: list[StepResult]

    def summary(self) -> dict[str, Any]:
        return {
            "scenario": self.scenario,
            "ok": self.ok,
            "steps": len(self.steps),
            "passed": sum(1 for step in self.steps if step.ok),
            "placeholders": self.placeholders,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            **self.summary(),
            "step_results": [step.to_dict() for step in self.steps],
        }
