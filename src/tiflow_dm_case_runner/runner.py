from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .eval import evaluate_cel, resolve_path
from .model import RenderedRequest, RunResult, Scenario, Step, StepResult
from .transport import Transport


def load_scenario(path: Path) -> Scenario:
    raw = load_document(path)
    scenario_raw = raw["scenario"]
    steps = [
        Step(
            operation_id=item["operation_id"],
            request=coerce_mapping(item["request"]),
            expect=coerce_mapping(item.get("expect", {})),
            save=coerce_nullable_mapping(item.get("save")),
            order=int(item.get("order", index)),
            request_type=item.get("request_type", "http"),
            description=item.get("description", ""),
            name=item.get("name", ""),
            stage=item.get("stage", ""),
        )
        for index, item in enumerate(raw.get("steps", []))
    ]
    steps.sort(key=lambda step: step.order)
    return Scenario(
        name=scenario_raw["name"],
        description=scenario_raw.get("description", ""),
        context=scenario_raw.get("context", {}),
        fixtures=raw.get("fixtures", {}),
        steps=steps,
    )


def load_document(path: Path) -> dict[str, Any]:
    text = path.read_text()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml  # type: ignore
        except ImportError as exc:
            raise RuntimeError(f"{path} is not JSON; install PyYAML to read YAML syntax") from exc
        return yaml.safe_load(text)


def coerce_mapping(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        return json.loads(value)
    raise TypeError(f"expected mapping or JSON string, got {type(value).__name__}")


def coerce_nullable_mapping(value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    return coerce_mapping(value)


class ScenarioRunner:
    def __init__(self, scenario: Scenario, transport: Transport) -> None:
        self.scenario = scenario
        self.transport = transport
        self.placeholders = dict(scenario.fixtures)

    def run(self, max_steps: int | None = None) -> RunResult:
        results: list[StepResult] = []
        selected_steps = self.scenario.steps[:max_steps] if max_steps else self.scenario.steps

        for step in selected_steps:
            rendered = self.render_request(step)
            response = self.transport.send(rendered, self.scenario.context)
            expected_status = int(step.expect.get("status_code", 200))
            ok = response.status_code == expected_status
            error = None

            try:
                ok = ok and evaluate_cel(str(step.expect.get("cel", "")), response.body)
            except Exception as exc:  # noqa: BLE001 - returned in the report for smoke debugging.
                ok = False
                error = str(exc)

            saved = self.save_placeholders(step, response.body) if ok else {}
            results.append(
                StepResult(
                    operation_id=step.operation_id,
                    ok=ok,
                    status_code=response.status_code,
                    expected_status_code=expected_status,
                    saved=saved,
                    error=error,
                )
            )
            if not ok:
                break

        return RunResult(
            scenario=self.scenario.name,
            ok=all(result.ok for result in results),
            placeholders=dict(self.placeholders),
            steps=results,
        )

    def render_request(self, step: Step) -> RenderedRequest:
        request = step.request
        values = self.values_from_env()
        path_values = {
            key: values[value_key]
            for key, value_key in request.get("path_params", {}).items()
            if value_key in values
        }
        body_values = {
            key: values[value_key]
            for key, value_key in request.get("body_params", {}).items()
            if value_key in values
        }
        template_values = {**values, **path_values, **body_values}

        return RenderedRequest(
            operation_id=step.operation_id,
            method=str(request["method"]).upper(),
            path=replace_templates(str(request["path"]), template_values),
            headers={str(key): str(value) for key, value in request.get("headers", {}).items()},
            query_params=request.get("query_params", {}),
            body=replace_templates(request.get("body", {}), template_values),
        )

    def values_from_env(self) -> dict[str, Any]:
        values = dict(self.placeholders)
        for key in list(values):
            env_key = f"DM_{key.upper()}"
            if env_key in os.environ:
                values[key] = os.environ[env_key]
        return values

    def save_placeholders(self, step: Step, body: dict[str, Any]) -> dict[str, Any]:
        saved: dict[str, Any] = {}
        if not step.save:
            return saved
        for item in step.save.get("placeholder", []):
            key = item["key"]
            value = resolve_path({"body": body}, item["eval"])
            self.placeholders[key] = value
            saved[key] = value
        return saved


def replace_templates(value: Any, mapping: dict[str, Any]) -> Any:
    if isinstance(value, str):
        rendered = value
        for key, replacement in mapping.items():
            rendered = rendered.replace("{" + key + "}", str(replacement))
        return rendered
    if isinstance(value, list):
        return [replace_templates(item, mapping) for item in value]
    if isinstance(value, dict):
        return {key: replace_templates(item, mapping) for key, item in value.items()}
    return value
