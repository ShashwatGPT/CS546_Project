"""Iterative schema regeneration, scoring, and concurrent threshold sweeps."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Iterable

from .atomizer import Atomizer
from .cache import SchemaCache
from .caller import ToolCaller
from .compressor import Compressor
from .schema import Schema
from .judges import Judge, SchemaJudge


@dataclass
class CompressionResult:
    schema: Schema
    score: float
    tau: float
    accepted: bool
    iterations: int


class Pipeline:
    def __init__(self, atomizer: Atomizer, compressor: Compressor, judge: Judge,
                 cache: SchemaCache, max_iterations: int = 10):
        if max_iterations < 1:
            raise ValueError("max_iterations must be at least 1")
        self.atomizer, self.compressor, self.judge, self.cache = atomizer, compressor, judge, cache
        self.max_iterations = max_iterations
        self._iterations: dict[tuple[str, str], int] = {}
        self._outcomes: dict[tuple[str, str], tuple[float, bool]] = {}

    def compress(self, schema: Schema, caller: ToolCaller, tau: float = 1.0) -> Schema:
        if not 0.0 <= tau <= 1.0:
            raise ValueError("tau must be between 0 and 1")
        cached = self.cache.get(self._cache_model(caller, tau), schema)
        if cached is not None:
            return cached
        current = schema
        best, best_score = schema, 1.0
        final_score, accepted = 1.0, True
        iterations = 0
        if not isinstance(self.judge, SchemaJudge) or not hasattr(caller, "regenerate"):
            atoms = self.atomizer.atomize(schema)
            compressed = self.atomizer.delete(schema, self.compressor.select(atoms, caller))
            self.cache.put(self._cache_model(caller, tau), schema, compressed)
            return compressed
        for _ in range(self.max_iterations):
            iterations += 1
            atoms = self.atomizer.atomize(current)
            selected = self.compressor.select(atoms, caller)
            if not selected:
                break
            reduced = self.atomizer.delete(current, selected)
            regenerated = caller.regenerate(reduced)
            score = self.judge.score(schema, regenerated)
            final_score = score
            if score >= tau:
                current = regenerated
                best, best_score = regenerated, score
            else:
                accepted = False
                break
        result = best if best_score >= tau else schema
        self.cache.put(self._cache_model(caller, tau), schema, result)
        key = (self._cache_model(caller, tau), schema.fingerprint())
        self._iterations[key] = iterations
        self._outcomes[key] = (final_score, accepted)
        return result

    def compress_result(self, schema: Schema, caller: ToolCaller, tau: float) -> CompressionResult:
        if isinstance(self.judge, SchemaJudge) and hasattr(caller, "regenerate"):
            result = self.compress(schema, caller, tau)
            key = (self._cache_model(caller, tau), schema.fingerprint())
            score, accepted = self._outcomes.get(key, (self.judge.score(schema, result), True))
            count = self._iterations.get(key, 0)
            return CompressionResult(result, score, tau, accepted, count)
        atoms = self.atomizer.atomize(schema)
        selected = self.compressor.select(atoms, caller)
        candidate = self.atomizer.delete(schema, selected)
        score = self.judge.score(schema, candidate)
        return CompressionResult(candidate if score >= tau else schema, score, tau, score >= tau, 1)

    def sweep(self, schema: Schema, caller: ToolCaller, taus: Iterable[float],
              max_workers: int | None = None) -> dict[float, CompressionResult]:
        values = list(taus)
        if any(not 0.0 <= tau <= 1.0 for tau in values):
            raise ValueError("every tau must be between 0 and 1")
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(self._run_tau, schema, caller, tau) for tau in values]
            return {tau: future.result() for tau, future in zip(values, futures)}

    def evaluate(self, schema: Schema, caller: ToolCaller, query: str) -> float:
        original = caller.call(schema, query)
        compressed = caller.call(self.compress(schema, caller), query)
        return self.judge.score(original, compressed)

    @staticmethod
    def _cache_model(caller: ToolCaller, tau: float) -> str:
        return f"{caller.name}@tau={tau:.8g}"

    def _run_tau(self, schema: Schema, caller: ToolCaller, tau: float) -> CompressionResult:
        return self.compress_result(schema, caller, tau)
