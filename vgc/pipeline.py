"""Reusable orchestration for per-atom scoring and concurrent tau sweeps."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Iterable

from .atomizer import Atomizer
from .cache import SchemaCache
from .caller import ToolCaller
from .compressor import Compressor
from .core import Atom
from .judges import Judge
from .schema import Schema


@dataclass(frozen=True)
class CompressionResult:
    schema: Schema
    atom_scores: dict[Atom, float]


class Pipeline:
    """Wire dataset-specific components into the shared compression algorithm."""

    def __init__(self, atomizer: Atomizer, compressor: Compressor, judge: Judge,
                 cache: SchemaCache):
        self.atomizer = atomizer
        self.compressor = compressor
        self.judge = judge
        self.cache = cache
        self._score_tables: dict[tuple[str, str], dict[Atom, float]] = {}

    def run_pipeline(self, schema: Schema, caller: ToolCaller, taus: Iterable[float],
                     max_workers: int | None = None) -> dict[float, CompressionResult]:
        # TODO : Have a loop that repeats this multiple times (every time we can tune tau, and retain the top candidates from previous iterations) <- kinda a like beam search.
        """Score each atom once, then remove eligible atoms meeting each tau."""
        thresholds = list(taus)
        if any(not 0 <= tau <= 1 for tau in thresholds):
            raise ValueError("every tau must be between 0 and 1")

        score_key = (caller.name, schema.fingerprint())
        atom_scores = self._score_tables.get(score_key)
        if atom_scores is None:
            atoms = self.atomizer.atomize(schema)
            atom_scores = {atom: self._score_atom(schema, atom, caller) for atom in atoms}
            self._score_tables[score_key] = atom_scores
        else:
            atoms = list(atom_scores)

        eligible = self.compressor.select(atoms, caller)
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(self._compress_at_tau, schema, caller, tau,
                                       atom_scores, eligible)
                       for tau in thresholds]
            return {tau: future.result() for tau, future in zip(thresholds, futures)}

    def _score_atom(self, schema: Schema, atom: Atom, caller: ToolCaller) -> float:
        ablated = self.atomizer.delete(schema, [atom])
        # TODO: enforce closed-book generation with no tool or external access.
        regenerated = caller.regenerate(ablated, atom)
        return self.judge.score_atom(schema, regenerated, atom)

    def _compress_at_tau(self, original: Schema, caller: ToolCaller, tau: float,
                         atom_scores: dict[Atom, float], eligible: list[Atom]) -> CompressionResult:
        cache_key = f"{caller.name}@tau={tau:.8g}"
        cached = self.cache.get(cache_key, original)
        if cached is not None:
            return CompressionResult(cached, atom_scores)
        # TODO : Remove multiple deletion at a time (since u or v can have same info but deleting both at a time leads to error)
        removed = [atom for atom in eligible if atom_scores[atom] >= tau] 
        compressed = self.atomizer.delete(original, removed)
        self.cache.put(cache_key, original, compressed)
        return CompressionResult(compressed, atom_scores)
