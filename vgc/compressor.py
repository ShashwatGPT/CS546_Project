"""Abstract interface for choosing candidate atoms independently of tau."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .caller import ToolCaller
from .core import Atom


class Compressor(ABC):
    @abstractmethod
    def select(self, atoms: list[Atom], caller: ToolCaller) -> list[Atom]:
        """Choose candidate atoms without using the tau threshold."""
