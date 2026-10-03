"""Atomization: split a schema into deletable atoms, and delete them again."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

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
        # TODO
        raise NotImplementedError

    def delete(self, schema: Schema, atoms: Iterable[Atom]) -> Schema:
        # TODO
        raise NotImplementedError
