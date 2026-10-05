"""Concrete function-calling tool schema: the shape BFCL and RoTBench use, and a name plus description for MetaTool."""
from __future__ import annotations

import copy
import hashlib
import json
from typing import Any

from .schema import Schema


class ToolSchema(Schema):
    """A function-calling tool schema, as BFCL and RoTBench give it:

        {"name": str, "description": str,
         "parameters": {"type": "object" | "dict", "properties": {...}, "required": [...]}}

    `parameters` is absent for description-only tools. MetaTool ships only natural-language descriptions keyed by tool
    name, so a MetaTool tool is wrapped as {"name": ..., "description": ...} before it is used here.
    """

    def __init__(self, data: dict[str, Any]):
        if not isinstance(data, dict) or not isinstance(data.get("name"), str):
            raise ValueError("a tool schema is a dict with a string 'name'")
        self.data = data

    @property
    def name(self) -> str:
        return self.data["name"]

    def to_dict(self) -> dict[str, Any]:
        return copy.deepcopy(self.data)

    def render(self) -> str:
        return json.dumps(self.data, ensure_ascii=False)

    def fingerprint(self) -> str:
        canonical = json.dumps(self.data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
