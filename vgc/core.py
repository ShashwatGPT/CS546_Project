"""Shared types."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Tuple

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


def spare_weakest_child(selected: Iterable[Atom], atoms: Iterable[Atom], scores: Mapping[Atom, float]) -> List[Atom]:
    """Drop from `selected` the lowest-scoring child of every parent whose children are all selected but which is not.

    Deleting every child of a parent deletes the parent's content, yet the parent's own score did not pass. Keeping the
    weakest child, the one the model recovers least well, leaves a trace of what the parent was about. Ties go to the
    child that comes first. A parent that is itself selected replaces its children, so nothing is spared there.
    """
    selected, atoms = list(selected), list(atoms)
    chosen = set(selected)
    spared = set()
    for parent in atoms:
        kids = children_of(atoms, parent)
        if parent not in chosen and kids and all(kid in chosen for kid in kids):
            spared.add(min(kids, key=lambda kid: scores[kid]))
    return [a for a in selected if a not in spared]


def deletions_at(scores: Mapping[Atom, float], tau: float, eligible: Iterable[Atom] | None = None) -> List[Atom]:
    """The atoms to delete at `tau` under the independent rule.

    An atom passes when its own score is at least `tau`. Only the coarsest passing atoms are kept, since a passing parent
    covers its children, and a parent whose children all pass but which does not keeps its weakest child.
    `eligible` limits the candidates; every atom in `scores` is considered when it is None.
    """
    atoms = list(scores)
    pool = atoms if eligible is None else [a for a in eligible if a in scores]
    return spare_weakest_child(coarsest(a for a in pool if scores[a] >= tau), atoms, scores)
