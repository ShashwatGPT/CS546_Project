"""Shared types."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict

ToolCall = Dict[str, Any]   # {"name": ..., "arguments": {...}} produced by an LLM
LLM = Callable[[str], str]  # prompt -> completion; any backend

@dataclass(frozen=True)
class Atom:
    """One deletable cell of a schema."""
    path: tuple  # where the cell lives in the schema
    kind: str    # e.g. "description_sentence", "enum", "example"; compressors select by kind
