from __future__ import annotations

import operator
from typing import Any


OPS = {
    "==": operator.eq,
    "!=": operator.ne,
}


def resolve_path(data: dict[str, Any], expression: str) -> Any:
    current: Any = data
    for part in expression.split("."):
        if isinstance(current, dict):
            current = current[part]
        else:
            raise KeyError(expression)
    return current


def evaluate_cel(expression: str, response_body: dict[str, Any]) -> bool:
    expression = expression.strip()
    if not expression:
        return True

    for token, op in OPS.items():
        if token in expression:
            left, right = [item.strip() for item in expression.split(token, 1)]
            left_value = resolve_path({"body": response_body}, left)
            right_value = parse_literal(right)
            return bool(op(left_value, right_value))

    raise ValueError(f"unsupported CEL expression: {expression}")


def parse_literal(value: str) -> Any:
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    if value == "true":
        return True
    if value == "false":
        return False
    if value.isdigit():
        return int(value)
    return value
