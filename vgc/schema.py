"""Abstract interface for tool schemas."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Schema(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the tool name."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Return the schema as nested JSON-compatible data."""

    @abstractmethod
    def render(self) -> str:
        """Render the schema for a model prompt."""

    @abstractmethod
    def fingerprint(self) -> str:
        """Return a stable identifier for the schema content."""
