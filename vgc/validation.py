"""Validation shared by schema, model, and score boundaries."""
from __future__ import annotations

import json
import math
import re


def finite_number(value, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite number")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(f"{label} must be a finite number") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be a finite number")
    return number


def unit_interval(value, label: str) -> float:
    number = finite_number(value, label)
    if not 0 <= number <= 1:
        raise ValueError(f"{label} must be in [0, 1]")
    return number


def positive_integer(value, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{label} must be a positive integer")
    return value


def validate_json(value) -> None:
    """Require JSON types, finite floats, string keys, and acyclic containers."""
    active = set()

    def visit(item):
        if isinstance(item, str):
            try:
                item.encode("utf-8")
            except UnicodeEncodeError as exc:
                raise ValueError("JSON strings must not contain unpaired Unicode surrogates") from exc
            return
        if item is None or isinstance(item, (bool, int)):
            return
        if isinstance(item, float):
            finite_number(item, "JSON number")
            return
        if not isinstance(item, (dict, list)):
            raise ValueError(f"Unsupported JSON type: {type(item).__name__}")
        if id(item) in active:
            raise ValueError("JSON containers must not contain cycles")
        active.add(id(item))
        if isinstance(item, dict):
            if any(not isinstance(key, str) for key in item):
                raise ValueError("JSON object keys must be strings")
            for key in item:
                visit(key)
            values = item.values()
        else:
            values = item
        for child in values:
            visit(child)
        active.remove(id(item))

    visit(value)


def strict_json_loads(text):
    """Reject duplicate keys and nonfinite values, including exponent overflow."""
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key!r}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    result = json.loads(text, object_pairs_hook=object_pairs, parse_constant=invalid_constant)
    validate_json(result)
    return result


def parse_json_reply(reply: str):
    """Strict JSON for the new model clients, allowing a complete outer Markdown fence."""
    text = reply.strip()
    match = re.fullmatch(r"```[a-zA-Z]*\s*\n(.*?)\n```", text, flags=re.DOTALL)
    if match:
        text = match.group(1).strip()
    return strict_json_loads(text)
