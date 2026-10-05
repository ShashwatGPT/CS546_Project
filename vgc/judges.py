"""Judge tool-call agreement and reconstructed schema atoms."""
from __future__ import annotations

from abc import ABC, abstractmethod
import re

from .core import Atom, ToolCall


class Judge(ABC):
    @abstractmethod
    def score(self, original: ToolCall, compressed: ToolCall) -> float:
        """Agreement of the two tool calls, in [0, 1]."""

    def score_atom(self, original, regenerated, atom: Atom) -> float:
        """Score one atom's reconstruction; judges may specialize the comparison."""
        expected = _atom_value(original.to_dict(), atom)
        if expected is _MISSING:
            return 0.0
        return float(expected == regenerated)


class ExactCallJudge(Judge):
    """1 if tool name and arguments match exactly, else 0."""

    def score(self, original: ToolCall, compressed: ToolCall) -> float:
        return float(original == compressed)


class ArgumentJudge(Judge):
    """Partial credit: same tool, fraction of arguments that match."""

    def score(self, original: ToolCall, compressed: ToolCall) -> float:
        if original.get("name") != compressed.get("name"):
            return 0.0
        expected = original.get("arguments", {})
        actual = compressed.get("arguments", {})
        if not expected:
            return 1.0 if not actual else 0.0
        return sum(actual.get(key) == value for key, value in expected.items()) / len(expected)


class SchemaJudge(Judge):
    """Compare regenerated schema content with the original schema."""

    def score(self, original, compressed) -> float:
        left = original.to_dict() if hasattr(original, "to_dict") else original
        right = compressed.to_dict() if hasattr(compressed, "to_dict") else compressed
        return _similarity(left, right)

    def score_atom(self, original, regenerated, atom: Atom) -> float:
        expected = _atom_value(original.to_dict(), atom)
        if expected is _MISSING:
            return 0.0
        return _similarity(expected, regenerated)


_MISSING = object()


def _atom_value(schema: dict, atom: Atom):
    path = atom.path
    if (atom.kind == "description_sentence" and len(path) >= 2
            and path[-2] == "description" and isinstance(path[-1], int)):
        try:
            parent = schema
            for part in path[:-2]:
                parent = parent[part]
            text = parent["description"]
        except (KeyError, TypeError):
            return _MISSING
        sentences = [match.group(0).strip() for match in re.finditer(r"[^.!?]+(?:[.!?]+|$)", text)
                     if match.group(0).strip()]
        index = path[-1]
        return sentences[index] if 0 <= index < len(sentences) else _MISSING
    value = schema
    try:
        for part in path:
            value = value[part]
    except (KeyError, IndexError, TypeError):
        return _MISSING
    return value


def _similarity(left, right) -> float:
    if left == right:
        return 1.0
    if isinstance(left, dict) and isinstance(right, dict):
        keys = set(left) | set(right)
        if not keys:
            return 1.0
        return sum(_similarity(left.get(key), right.get(key)) if key in left and key in right else 0.0 for key in keys) / len(keys)
    if isinstance(left, list) and isinstance(right, list):
        width = max(len(left), len(right))
        if not width:
            return 1.0
        return sum(_similarity(left[i], right[i]) if i < len(left) and i < len(right) else 0.0 for i in range(width)) / width
    return 0.0
