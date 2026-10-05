"""Compression: choose which atoms to delete for a given model."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .caller import ToolCaller
from .core import Atom


class Compressor(ABC):
    def __init__(self, kinds: set[str]):
        self.kinds = kinds

    @abstractmethod
    def select(self, atoms: list[Atom], caller: ToolCaller) -> list[Atom]:
        """Atoms to delete for this model; may depend on its pre-training bias."""


class KindCompressor(Compressor):
    """Select all atoms whose kind is eligible."""

    def select(self, atoms: list[Atom], caller: ToolCaller) -> list[Atom]:
        return [atom for atom in atoms if atom.kind in self.kinds]
