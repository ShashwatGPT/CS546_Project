"""Atomization: split a schema into deletable atoms, and delete them again."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable
import copy
import re

from .core import Atom
from .schema import Schema


class Atomizer(ABC):
    @abstractmethod
    def atomize(self, schema: Schema) -> list[Atom]:
        """Non-overlapping deletable atoms; the call contract (name, keys, types, required) is never included."""

    @abstractmethod
    def delete(self, schema: Schema, atoms: Iterable[Atom]) -> Schema:
        """A copy of the schema with the given atoms removed."""


class ToolSchemaAtomizer(Atomizer):
    """Atomizer for MCP / function-calling tool schemas, addressing atoms by JSON path."""

    def atomize(self, schema: Schema) -> list[Atom]:
        atoms: list[Atom] = []
        data = schema.to_dict()

        def visit(value, path):
            if isinstance(value, dict):
                for key, child in value.items():
                    if key in {"description", "examples", "example", "enum", "default", "title", "deprecated"}:
                        if key == "description" and isinstance(child, str):
                            parts = [m.group(0) for m in re.finditer(r"[^.!?]+(?:[.!?]+|$)", child) if m.group(0).strip()]
                            if len(parts) > 1:
                                for index in range(len(parts)):
                                    atoms.append(Atom(path + (key, index), "description_sentence"))
                            elif child:
                                atoms.append(Atom(path + (key,), "description_sentence"))
                        else:
                            atoms.append(Atom(path + (key,), key))
                    else:
                        visit(child, path + (key,))
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    visit(child, path + (index,))

        visit(data, ())
        return atoms

    def delete(self, schema: Schema, atoms: Iterable[Atom]) -> Schema:
        result = schema.to_dict()
        grouped: dict[tuple, list[int]] = {}
        for atom in atoms:
            if len(atom.path) >= 2 and atom.path[-2] == "description" and isinstance(atom.path[-1], int):
                grouped.setdefault(atom.path[:-1], []).append(atom.path[-1])
            else:
                self._remove(result, atom.path)
        for path, indexes in grouped.items():
            parent = self._get(result, path)
            if not isinstance(parent, dict) or not isinstance(parent.get("description"), str):
                continue
            sentences = [m.group(0) for m in re.finditer(r"[^.!?]+(?:[.!?]+|$)", parent["description"]) if m.group(0).strip()]
            removed = set(indexes)
            remaining = "".join(sentence for i, sentence in enumerate(sentences) if i not in removed).strip()
            if remaining:
                parent["description"] = remaining
            else:
                parent.pop("description", None)
        return type(schema)(result) if type(schema).__name__ == "ToolSchema" else schema.__class__(result)

    @staticmethod
    def _get(data, path):
        value = data
        for part in path:
            value = value[part]
        return value

    @staticmethod
    def _remove(data, path):
        if not path:
            return
        parent = data
        try:
            for part in path[:-1]:
                parent = parent[part]
            target = path[-1]
            if isinstance(parent, dict):
                parent.pop(target, None)
            elif isinstance(parent, list) and isinstance(target, int) and 0 <= target < len(parent):
                parent.pop(target)
        except (KeyError, IndexError, TypeError):
            return
