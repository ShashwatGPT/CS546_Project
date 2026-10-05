"""Abstract interface for caching compression results."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .schema import Schema


class SchemaCache(ABC):
    @abstractmethod
    def get(self, model: str, schema: Schema) -> Schema | None:
        """Return a cached result when available."""

    @abstractmethod
    def put(self, model: str, schema: Schema, compressed: Schema) -> None:
        """Store a compression result."""
