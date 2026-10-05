"""Tool calling: the model under test produces a tool call from a schema and a query."""
from __future__ import annotations

from abc import ABC, abstractmethod
import json
import re

from .core import LLM, ToolCall
from .schema import Schema, ToolSchema


class ToolCaller(ABC):
    name: str  # identifies the model; compressed schemas are cached per model

    @abstractmethod
    def call(self, schema: Schema, query: str) -> ToolCall:
        """The tool call the model makes for `query` when shown `schema`."""

    @abstractmethod
    def regenerate(self, compressed: Schema) -> Schema:
        """Regenerate a schema from the atom-removed schema."""


class LLMToolCaller(ToolCaller):
    """Prompts an LLM with the schema and query, and parses its tool call."""

    def __init__(self, name: str, model: LLM):
        self.name, self.model = name, model

    def call(self, schema: Schema, query: str) -> ToolCall:
        prompt = ("Given the JSON tool schema and user request, return only a JSON object with keys "
                  '"name" and "arguments".\nSchema:\n' + schema.render() + "\nRequest:\n" + query)
        raw = self.model(prompt)
        try:
            value = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            match = re.search(r"\{.*\}", str(raw), re.DOTALL)
            try:
                value = json.loads(match.group(0)) if match else None
            except json.JSONDecodeError:
                value = None
        if (isinstance(value, dict) and isinstance(value.get("name"), str)
                and isinstance(value.get("arguments"), dict)):
            return {"name": value["name"], "arguments": value["arguments"]}
        return {"name": None, "arguments": {}}

    def regenerate(self, compressed: Schema) -> Schema:
        """Regenerate a full schema using only the schema that remains after atom removal."""
        prompt = ("Reconstruct a complete, valid tool schema from the compressed schema below. "
                  "Preserve its tool name and contract, and infer any omitted descriptive details. "
                  "Return only the complete JSON schema object.\nCompressed schema:\n" + compressed.render())
        raw = self.model(prompt)
        try:
            data = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            match = re.search(r"\{.*\}", str(raw), re.DOTALL)
            try:
                data = json.loads(match.group(0)) if match else None
            except json.JSONDecodeError:
                data = None
        return ToolSchema(data) if isinstance(data, dict) and data.get("name") == compressed.name else compressed
