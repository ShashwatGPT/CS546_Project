"""Wire modular components into per-atom verification and concurrent tau sweeps."""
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


@dataclass
class CompressionResult:
    schema: Schema
    atom_scores: dict[Atom, float]


class Pipeline:
    def __init__(self, atomizer: Atomizer, compressor: Compressor, judge: Judge,
                 cache: SchemaCache):
        self.atomizer = atomizer
        self.compressor = compressor
        self.judge = judge
        self.cache = cache
        self._score_tables: dict[tuple[str, str], dict[Atom, float]] = {}

    def run_pipeline(self, schema: Schema, caller: ToolCaller, taus: Iterable[float],
                     max_workers: int | None = None) -> dict[float, CompressionResult]:
        """Score each atom once, then run independent threshold-only removal sweeps."""
        thresholds = list(taus)
        if any(not 0 <= tau <= 1 for tau in thresholds):
            raise ValueError("every tau must be between 0 and 1")
        score_key = (caller.name, schema.fingerprint())
        atom_scores = self._score_tables.get(score_key)
        if atom_scores is None:
            atoms = self.atomizer.atomize(schema)
            eligible = self.compressor.select(atoms, caller)
            atom_scores = {atom: self._score_atom(schema, atom, caller) for atom in atoms}
            self._score_tables[score_key] = atom_scores
        else:
            eligible = self.compressor.select(list(atom_scores), caller)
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
        cache_model = f"{caller.name}@tau={tau:.8g}"
        cached = self.cache.get(cache_model, original)
        if cached is not None:
            return CompressionResult(cached, atom_scores)

        removed = [atom for atom in eligible if atom_scores[atom] >= tau]
        result = self.atomizer.delete(original, removed)
        self.cache.put(cache_model, original, result)
        return CompressionResult(result, atom_scores)
