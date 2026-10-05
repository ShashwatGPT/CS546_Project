"""Tool schemas: the object that is atomized, compressed, cached and shown to the model."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any
import copy
import hashlib
import json


class Schema(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name; part of the call contract, never deleted."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """The raw schema as nested JSON."""

    @abstractmethod
    def render(self) -> str:
        """The text shown to the model in its prompt."""

    @abstractmethod
    def fingerprint(self) -> str:
        """Stable content hash; equal schemas share a cache entry, edited ones do not."""


class ToolSchema(Schema):
    """An MCP / function-calling tool schema."""

    def __init__(self, data: dict[str, Any]):
        self.data = copy.deepcopy(data)

    @property
    def name(self) -> str:
        return self.data["name"]

    def to_dict(self) -> dict[str, Any]:
        return copy.deepcopy(self.data)

    def render(self) -> str:
        return json.dumps(self.data, ensure_ascii=False, indent=2)

    def fingerprint(self) -> str:
        canonical = json.dumps(self.data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
