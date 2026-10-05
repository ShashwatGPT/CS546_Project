"""Abstract model interface for tool calls and closed-book atom regeneration."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from .core import Atom, ToolCall
from .schema import Schema


class ToolCaller(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Stable identifier for the model being evaluated."""

    @abstractmethod
    def call(self, schema: Schema, query: str) -> ToolCall:
        """Return the model's tool call for a query and schema."""

    @abstractmethod
    def regenerate_closed_book(self, compressed: Schema, atom: Atom) -> Any:
        """Regenerate one atom with tools and external retrieval disabled.

        Implementations must make this request without exposing callable tools,
        browsing, retrieval, or other external information sources to the model.
        """
