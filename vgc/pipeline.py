"""Reusable orchestration for per-atom scoring and concurrent tau sweeps."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from threading import Lock
from typing import Iterable

from .atomizer import Atomizer
from .cache import SchemaCache
from .caller import ToolCaller
from .compressor import Compressor
from .config import HYPERPARAMETERS
from .core import Atom, coarsest
from .judges import Judge
from .schema import Schema


@dataclass(frozen=True)
class CompressionResult:
    schema: Schema
    atom_scores: dict[Atom, float]


class Pipeline:
    """Wire dataset-specific components into the shared compression algorithm."""

    def __init__(self, atomizer: Atomizer, compressor: Compressor, judge: Judge,
                 cache: SchemaCache, beam_width: int = HYPERPARAMETERS.beam_width,
                 use_beam: bool = HYPERPARAMETERS.use_beam):
        if beam_width < 1:
            raise ValueError("beam_width must be at least 1")
        self.atomizer = atomizer
        self.compressor = compressor
        self.judge = judge
        self.cache = cache
        self.beam_width = beam_width
        self.use_beam = use_beam
        self._score_tables: dict[tuple[str, str], dict[Atom, float]] = {}
        self._joint_scores: dict[tuple[str, str, frozenset[Atom]], float] = {}
        self._joint_score_locks: dict[tuple[str, str, frozenset[Atom]], Lock] = {}
        self._joint_score_locks_guard = Lock()

    def run_pipeline(self, schema: Schema, caller: ToolCaller, taus: Iterable[float],
                     max_workers: int | None = None) -> dict[float, CompressionResult]:
        """Score every atom once, then pick the atoms to delete for each tau.

        By default the independent rule: delete the coarsest atoms whose own score is at least tau. With `use_beam`,
        a beam search also requires the whole set to pass a joint check.
        """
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

        eligible = list(dict.fromkeys(atom for atom in self.compressor.select(atoms, caller)
                                      if atom in atom_scores))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(self._compress_at_tau, schema, caller, tau,
                                       atom_scores, eligible)
                       for tau in thresholds]
            return {tau: future.result() for tau, future in zip(thresholds, futures)}

    def _score_atom(self, schema: Schema, atom: Atom, caller: ToolCaller) -> float:
        ablated = self.atomizer.mask(schema, [atom])
        regenerated = caller.regenerate_closed_book(ablated, atom)
        return self._checked_score(schema, regenerated, atom)

    def _checked_score(self, schema: Schema, regenerated: object, atom: Atom) -> float:
        score = self.judge.score_atom(schema, regenerated, atom)
        if not 0 <= score <= 1:
            raise ValueError(f"judge score for {atom} must be in [0, 1], got {score}")
        return score

    def _compress_at_tau(self, original: Schema, caller: ToolCaller, tau: float,
                         atom_scores: dict[Atom, float], eligible: list[Atom]) -> CompressionResult:
        cache_key = f"{caller.name}@tau={tau:.8g}@{'beam' if self.use_beam else 'independent'}"
        cached = self.cache.get(cache_key, original)
        if cached is not None:
            return CompressionResult(cached, atom_scores)

        # Every atom is scored once so a tau sweep is free, but only the coarsest passing atoms are deleted: a passing
        # parent covers its children, and a failing parent leaves its passing children as the finer cut.
        candidates = coarsest(atom for atom in eligible if atom_scores[atom] >= tau)
        beam: list[tuple[frozenset[Atom], float]] = [(frozenset(), 1.0)]
        if not self.use_beam:
            # Independent rule: every coarsest atom that passes on its own is deleted, with no joint check.
            beam = [(frozenset(candidates), 1.0)]
        else:
            for atom in candidates:
                expanded = list(beam)
                for removed, _ in beam:
                    proposal = removed | {atom}
                    score = self._joint_score(original, proposal, atom_scores, caller)
                    if score >= tau:
                        expanded.append((proposal, score))
                # Prefer the deletion that saves the most; use joint fidelity to break ties.
                best_by_set = {removed: score for removed, score in expanded}
                beam = sorted(best_by_set.items(), key=lambda state: (self._saved(original, state[0]), state[1]),
                              reverse=True)[:self.beam_width]

        best_removed = beam[0][0]
        removed_atoms = [atom for atom in eligible if atom in best_removed]
        compressed = self.atomizer.delete(original, removed_atoms)
        self.cache.put(cache_key, original, compressed)
        return CompressionResult(compressed, atom_scores)

    def _saved(self, original: Schema, removed: frozenset[Atom]) -> int:
        """Characters of the rendered schema the deletion removes; what the beam maximizes (atoms count for nothing)."""
        return len(original.render()) - len(self.atomizer.delete(original, removed).render())

    def _joint_score(self, original: Schema, removed: frozenset[Atom],
                     atom_scores: dict[Atom, float], caller: ToolCaller) -> float:
        if len(removed) == 1:
            return atom_scores[next(iter(removed))]

        key = (caller.name, original.fingerprint(), removed)
        with self._joint_score_locks_guard:
            lock = self._joint_score_locks.setdefault(key, Lock())
        with lock:
            cached = self._joint_scores.get(key)
            if cached is not None:
                return cached

            masked = self.atomizer.mask(original, removed)
            scores = [self._checked_score(original, caller.regenerate_closed_book(masked, atom), atom)
                      for atom in removed]
            joint_score = min(scores, default=1.0)
            self._joint_scores[key] = joint_score
            return joint_score
