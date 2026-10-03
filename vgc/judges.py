"""Judging: compare the tool call made with the compressed schema to the original one."""
from __future__ import annotations

from abc import ABC, abstractmethod

from .core import ToolCall


class Judge(ABC):
    @abstractmethod
    def score(self, original: ToolCall, compressed: ToolCall) -> float:
        """Agreement of the two tool calls, in [0, 1]."""


class ExactCallJudge(Judge):
    """1 if tool name and arguments match exactly, else 0."""

    def score(self, original: ToolCall, compressed: ToolCall) -> float:
        raise NotImplementedError


class ArgumentJudge(Judge):
    """Partial credit: same tool, fraction of arguments that match."""

    def score(self, original: ToolCall, compressed: ToolCall) -> float:
        raise NotImplementedError
