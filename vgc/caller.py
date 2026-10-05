"""Tool calling: the model under test produces a tool call from a schema and a query."""
from __future__ import annotations

from abc import ABC, abstractmethod
import json
import re
from typing import Any

from .core import Atom, LLM, ToolCall
from .schema import Schema


class ToolCaller(ABC):
    name: str  # identifies the model; compressed schemas are cached per model

    @abstractmethod
    def call(self, schema: Schema, query: str) -> ToolCall:
        """The tool call the model makes for `query` when shown `schema`."""

    @abstractmethod
    def regenerate(self, compressed: Schema, atom: Atom) -> Any:
        """Regenerate one hidden atom from the schema that remains."""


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

    def regenerate(self, compressed: Schema, atom: Atom) -> Any:
        """Regenerate one removed atom from the remaining schema."""
        prompt = ("Reconstruct only the hidden schema atom described below, using the remaining "
                  "schema as context. Return only the atom value as JSON or plain text.\n"
                  f"Atom kind: {atom.kind}\nAtom path: {atom.path}\n"
                  "Remaining schema:\n" + compressed.render())
        raw = self.model(prompt)
        try:
            return json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            match = re.search(r"\{.*\}", str(raw), re.DOTALL)
            try:
                return json.loads(match.group(0)) if match else str(raw).strip()
            except json.JSONDecodeError:
                return str(raw).strip()
