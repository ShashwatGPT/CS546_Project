"""Abstract orchestration interface for per-atom scoring and tau sweeps."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterable

from .caller import ToolCaller
from .core import Atom
from .schema import Schema


@dataclass(frozen=True)
class CompressionResult:
    schema: Schema
    atom_scores: dict[Atom, float]


class Pipeline(ABC):
    @abstractmethod
    def run_pipeline(self, schema: Schema, caller: ToolCaller, taus: Iterable[float],
                     max_workers: int | None = None
                     ) -> dict[float, CompressionResult]:
        """Run per-atom scoring and return compressed schemas for the requested thresholds."""
