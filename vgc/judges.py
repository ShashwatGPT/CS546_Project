"""Abstract interface for scoring the fidelity of a regenerated atom."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .core import Atom
from .schema import Schema


class Judge(ABC):
    @abstractmethod
    def score_atom(self, original: Schema, regenerated: object, atom: Atom) -> float:
        """Score reconstruction fidelity for one atom in the range [0, 1]."""
