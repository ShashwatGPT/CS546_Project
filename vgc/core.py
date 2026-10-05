"""Shared types."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

ToolCall = Dict[str, Any]   # {"name": ..., "arguments": {...}} produced by an LLM
LLM = Callable[[str], str]  # prompt -> completion; any backend

@dataclass(frozen=True)
class Atom:
    """One deletable cell of a schema. Atoms form a forest: a coarse atom contains its finer children."""
    path: tuple                           # where the cell lives in the schema
    kind: str                             # e.g. "description_sentence", "enum", "default"; compressors select by kind
    level: int = 0                        # depth in the forest; 0 = coarsest, deleting it deletes every descendant
    parent: Optional[tuple] = None        # path of the containing atom, None for a root
    span: Optional[Tuple[int, int]] = None  # [start, end) in the text at `path[:-1]`, for sentence atoms


def is_within(path: tuple, ancestor: tuple) -> bool:
    """True if `path` lies strictly inside `ancestor`."""
    return len(path) > len(ancestor) and path[:len(ancestor)] == ancestor


def roots(atoms: Iterable[Atom]) -> List[Atom]:
    """The coarsest atoms: those with no parent."""
    return [a for a in atoms if a.parent is None]


def coarsest(atoms: Iterable[Atom]) -> List[Atom]:
    """The atoms with no ancestor in the collection: deleting them deletes the rest, so the rest are redundant."""
    atoms = list(atoms)
    return [a for a in atoms if not any(is_within(a.path, b.path) for b in atoms)]


def children_of(atoms: Iterable[Atom], atom: Atom) -> List[Atom]:
    """Direct children of `atom`."""
    return [a for a in atoms if a.parent == atom.path]
