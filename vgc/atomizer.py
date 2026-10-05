"""Abstract interface for splitting schemas into independently removable atoms."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from .core import Atom
from .schema import Schema


class Atomizer(ABC):
    @abstractmethod
    def atomize(self, schema: Schema) -> list[Atom]:
        """Return the deletable atoms in a schema."""

    @abstractmethod
    def delete(self, schema: Schema, atoms: Iterable[Atom]) -> Schema:
        """Return a schema with the specified atoms removed."""

    def mask(self, schema: Schema, atoms: Iterable[Atom]) -> Schema:
        """Return the schema shown to the model for closed-book regeneration: the atoms removed, each leaving a marker.

        Defaults to `delete` for atomizers with no marker.
        """
        return self.delete(schema, atoms)
