"""Tool calling: the model under test produces a tool call from a schema and a query."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .core import LLM, ToolCall
from .schema import Schema


class ToolCaller(ABC):
    name: str  # identifies the model; compressed schemas are cached per model

    @abstractmethod
    def call(self, schema: Schema, query: str) -> ToolCall:
        """The tool call the model makes for `query` when shown `schema`."""


class LLMToolCaller(ToolCaller):
    """Prompts an LLM with the schema and query, and parses its tool call."""

    def __init__(self, name: str, model: LLM):
        self.name, self.model = name, model

    def call(self, schema: Schema, query: str) -> ToolCall:
        raise NotImplementedError
