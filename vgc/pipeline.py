"""The fixed workflow. Only the components vary; subclass them, not this class.

    schema -> Atomizer -> Compressor (per model) -> cache
    query  -> ToolCaller(original) vs ToolCaller(compressed) -> Judge
"""
from __future__ import annotations

from .atomizer import Atomizer
from .cache import SchemaCache
from .caller import ToolCaller
from .compressor import Compressor
from .schema import Schema
from .judges import Judge


class Pipeline:
    def __init__(self, atomizer: Atomizer, compressor: Compressor, judge: Judge, cache: SchemaCache):
        self.atomizer, self.compressor, self.judge, self.cache = atomizer, compressor, judge, cache

    def compress(self, schema: Schema, caller: ToolCaller) -> Schema:
        """Compressed schema for this model, computed once and then served from the cache."""
        compressed = self.cache.get(caller.name, schema)
        if compressed is None:
            atoms = self.atomizer.atomize(schema)
            compressed = self.atomizer.delete(schema, self.compressor.select(atoms, caller))
            self.cache.put(caller.name, schema, compressed)
        return compressed

    def evaluate(self, schema: Schema, caller: ToolCaller, query: str) -> float:
        """Judge the call made with the compressed schema against the call made with the original."""
        original = caller.call(schema, query)
        compressed = caller.call(self.compress(schema, caller), query)
        return self.judge.score(original, compressed)
