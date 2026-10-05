"""Wire modular components into iterative compression and a concurrent tau sweep."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Iterable

from .atomizer import Atomizer
from .cache import SchemaCache
from .caller import ToolCaller
from .compressor import Compressor
from .judges import Judge
from .schema import Schema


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
        self.atomizer = atomizer
        self.compressor = compressor
        self.judge = judge
        self.cache = cache
        self.max_iterations = max_iterations

    def run_pipeline(self, schema: Schema, caller: ToolCaller, taus: Iterable[float],
                     max_workers: int | None = None) -> dict[float, CompressionResult]:
        """Run independent iterative compression jobs concurrently, one per tau."""
        thresholds = list(taus)
        if any(not 0 <= tau <= 1 for tau in thresholds):
            raise ValueError("every tau must be between 0 and 1")
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(self._compress_at_tau, schema, caller, tau)
                       for tau in thresholds]
            return {tau: future.result() for tau, future in zip(thresholds, futures)}

    def _compress_at_tau(self, original: Schema, caller: ToolCaller, tau: float) -> CompressionResult:
        cache_model = f"{caller.name}@tau={tau:.8g}"
        cached = self.cache.get(cache_model, original)
        if cached is not None:
            score = self.judge.score(original, cached)
            return CompressionResult(cached, score, tau, score >= tau, 0)

        current = original
        last_score = 1.0
        accepted = True
        iterations = 0
        for _ in range(self.max_iterations):
            atoms = self.atomizer.atomize(current)
            selected = self.compressor.select(atoms, caller)
            if not selected:
                break

            compressed = self.atomizer.delete(current, selected)
            regenerated = caller.regenerate(compressed) if hasattr(caller, "regenerate") else compressed
            last_score = self.judge.score(original, regenerated)
            iterations += 1
            if last_score < tau:
                accepted = False
                break
            current = regenerated

        # Cache the most recently accepted state, even if the next iteration failed.
        result = current
        self.cache.put(cache_model, original, result)
        return CompressionResult(result, last_score, tau, accepted, iterations)
