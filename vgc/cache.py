"""Cache of compressed schemas: (model, original schema) -> compressed schema."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .schema import Schema


class SchemaCache(ABC):
    @abstractmethod
    def get(self, model: str, schema: Schema) -> Schema | None:
        """The cached compressed version of `schema` for `model`, if any."""

    @abstractmethod
    def put(self, model: str, schema: Schema, compressed: Schema) -> None:
        """Store the compressed version of `schema` for `model`."""


class InMemoryCache(SchemaCache):
    def __init__(self):
        self.store: dict[tuple[str, str], Schema] = {}

    def get(self, model: str, schema: Schema) -> Schema | None:
        return self.store.get(self.key(model, schema))

    def put(self, model: str, schema: Schema, compressed: Schema) -> None:
        self.store[self.key(model, schema)] = compressed

    @staticmethod
    def key(model: str, schema: Schema) -> tuple[str, str]:
        return model, schema.fingerprint()  # keyed by content, so an edited schema misses
