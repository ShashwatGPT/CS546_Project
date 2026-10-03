"""Compression: choose which atoms to delete for a given model."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .caller import ToolCaller
from .core import Atom


class Compressor(ABC):
    def __init__(self, kinds: set[str]):
        self.kinds = kinds  # atom kinds eligible for deletion, fixed before compression

    @abstractmethod
    def select(self, atoms: list[Atom], caller: ToolCaller) -> list[Atom]:
        """Atoms to delete for this model; may depend on its pre-training bias."""


class KindCompressor(Compressor):
    """Selects atoms whose kind is eligible."""

    def select(self, atoms: list[Atom], caller: ToolCaller) -> list[Atom]:
        raise NotImplementedError
