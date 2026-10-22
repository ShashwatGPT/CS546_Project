"""Concrete atomizer for function-calling tool schemas: a tree of deletable atoms."""
from __future__ import annotations

import re
from typing import Any, Iterable

from .atomizer import Atomizer
from .config import HYPERPARAMETERS
from .core import Atom, is_within
from .schema import Schema
from .tool_schema import ToolSchema


_BOUNDARY = re.compile(r"[.!?][\"')\]]*\s+")
_ABBREVIATIONS = set(HYPERPARAMETERS.sentence_abbreviations)
_INITIALS = re.compile(r"(?:[A-Za-z]\.)*[A-Za-z]")  # "U.S", "J"
_WORD = re.compile(r"\S+")
_TEXT_KINDS = {"description", "param_description"}


def split_sentences(text: str) -> list[tuple[int, int]]:
    """Cut `text` into consecutive [start, end) segments that tile it exactly; a segment is a sentence plus the whitespace after it."""
    if not text:
        return []
    cuts = [0]
    for m in _BOUNDARY.finditer(text):
        if m.end() == len(text) or text[m.end()].islower():
            continue
        if text[m.start()] == ".":
            tokens = text[:m.start()].split()
            word = tokens[-1].lstrip("\"'([{") if tokens else ""  # "(e.g" is the abbreviation "e.g"
            if word.lower() in _ABBREVIATIONS or _INITIALS.fullmatch(word):
                continue
        cuts.append(m.end())
    cuts.append(len(text))
    return list(zip(cuts, cuts[1:]))


def head(text: str, fraction: float) -> str | None:
    """The first `fraction` of the words of `text`, at least one.

    None when there is nothing to hint with (a single word, or a fraction that keeps every word).
    """
    words = list(_WORD.finditer(text))
    keep = max(1, round(fraction * len(words)))
    if keep >= len(words):
        return None
    return text[:words[keep - 1].end()].rstrip(" ,;:.-")


def _resolve(data: Any, path: tuple) -> Any:
    for step in path:
        data = data[step]
    return data


class ToolSchemaAtomizer(Atomizer):
    """Atomizer for function-calling tool schemas, addressing atoms by JSON path.

    Components, each a coarse atom (level 0) with finer children (level 1) when it has more than one part:

        tool / parameter description   description            -> description_sentence
        enum                           enum                   -> enum_value
        default                        default                -> (none: a value is one claim)
        optional property              optional_property      -> its own components, one level deeper

    `delete` removes atoms wholly: nothing of a deleted atom stays in the compressed schema. The one exception is
    structural: deleting an optional property removes its content but keeps its key and `type`, so the model still
    knows the parameter exists.

    `mask` is for the closed-book regeneration prompt: each removed piece leaves a marker where it was, so the model
    knows where to fill in, and with `mask_with_kind` the marker also says what (`[MASK:enum_value]`). A text atom
    additionally keeps its first `keep_fraction` of words (at least one) before the marker, so the model knows
    what the text was about: `Visibility [MASK:param_description]`. An enum or default keeps its key with the marker
    as value, a property keeps its key and `type` with the marker as its description, and an enum value is replaced
    in the list.

    Property keys and types are part of the call contract and are never removed. A required property is not an atom
    at all, but its description, enum and default are; an optional property is an atom whose content can be removed.
    Siblings never overlap; only an atom and its descendants share content, so a deletion set is
    reduced to its coarsest members and nothing is removed twice.
    """

    def __init__(self, keep_fraction: float = HYPERPARAMETERS.keep_fraction,
                 mask_with_kind: bool = HYPERPARAMETERS.mask_with_kind,
                 mask_marker: str = HYPERPARAMETERS.mask_marker,
                 mask_kind_marker: str = HYPERPARAMETERS.mask_kind_marker):
        if not 0 < keep_fraction < 1:
            raise ValueError("keep_fraction must be between 0 and 1, exclusive")
        self.keep_fraction, self.mask_with_kind = keep_fraction, mask_with_kind
        self.mask_marker, self.mask_kind_marker = mask_marker, mask_kind_marker

    def marker(self, atom: Atom) -> str:
        return self.mask_kind_marker.format(kind=atom.kind) if self.mask_with_kind else self.mask_marker

    def head(self, text: str) -> str | None:
        return head(text, self.keep_fraction)

    def atomize(self, schema: Schema) -> list[Atom]:
        data = schema.to_dict()
        atoms: list[Atom] = []
        self._text(atoms, data, (), None, "description", "description")
        if isinstance(data.get("parameters"), dict):
            self._node(atoms, data["parameters"], ("parameters",), None)
        return atoms

    def delete(self, schema: Schema, atoms: Iterable[Atom]) -> Schema:
        return self._apply(schema, atoms, masked=False)

    def mask(self, schema: Schema, atoms: Iterable[Atom]) -> Schema:
        return self._apply(schema, atoms, masked=True)

    def _apply(self, schema: Schema, atoms: Iterable[Atom], masked: bool) -> Schema:
        atoms = list(atoms)
        paths = {a.path for a in atoms}
        live = [a for a in atoms if not any(is_within(a.path, p) for p in paths)]
        data = schema.to_dict()
        sentences: dict[tuple, dict[int, Atom]] = {}
        values: dict[tuple, dict[int, Atom]] = {}
        for a in live:
            holder, key = _resolve(data, a.path[:-1]), a.path[-1]
            if a.kind.endswith("_sentence"):
                sentences.setdefault(a.path[:-1], {})[key] = a
            elif a.kind == "enum_value":
                values.setdefault(a.path[:-1], {})[key] = a
            elif a.kind == "optional_property":
                holder[key] = self._bare_property(holder[key], a, masked)
            elif not masked:
                holder.pop(key)
            elif a.kind in _TEXT_KINDS:
                holder[key] = self._hint(holder[key], a)
            else:
                holder[key] = self.marker(a)
        for path, picked in sentences.items():
            self._drop_sentences(data, path, picked, masked)
        for path, picked in values.items():
            holder, key = _resolve(data, path[:-1]), path[-1]
            if masked:
                holder[key] = [self.marker(picked[i]) if i in picked else v for i, v in enumerate(holder[key])]
                continue
            kept = [v for i, v in enumerate(holder[key]) if i not in picked]
            if kept:
                holder[key] = kept
            else:
                holder.pop(key)  # every literal gone is the same as the keyword gone
        return ToolSchema(data)

    def _bare_property(self, prop: dict, atom: Atom, masked: bool) -> dict:
        """A property reduced to its key's contract: its `type`, plus the marker as its description when masked."""
        bare = {"type": prop["type"]} if "type" in prop else {}
        if masked:
            bare["description"] = self.marker(atom)
        return bare

    def _hint(self, text: str, atom: Atom) -> str:
        """The head of `text`, if it has one, then the marker."""
        kept = self.head(text)
        return self.marker(atom) if kept is None else kept + " " + self.marker(atom)

    def _drop_sentences(self, data: dict, path: tuple, picked: dict[int, Atom], masked: bool) -> None:
        holder, key = _resolve(data, path[:-1]), path[-1]
        text = holder[key]
        segments = split_sentences(text)
        for i, atom in picked.items():
            if i >= len(segments) or segments[i] != atom.span:
                raise ValueError(f"atom {atom.path} does not match the schema it is deleted from")
        if masked:
            parts = []
            for i, (s, e) in enumerate(segments):
                segment = text[s:e]
                if i in picked:
                    body = segment.rstrip()
                    segment = self._hint(body, picked[i]) + segment[len(body):]
                parts.append(segment)
            holder[key] = "".join(parts)
            return
        kept = "".join(text[s:e] for i, (s, e) in enumerate(segments) if i not in picked)
        if len(segments) - 1 in picked:
            kept = kept.rstrip()
        if kept.strip():
            holder[key] = kept
        else:
            holder.pop(key)

    @staticmethod
    def _add(atoms: list[Atom], path: tuple, kind: str, parent: Atom | None, span=None) -> Atom:
        atom = Atom(path, kind, parent.level + 1 if parent else 0, parent.path if parent else None, span)
        atoms.append(atom)
        return atom

    def _text(self, atoms, node: dict, path: tuple, parent: Atom | None, key: str, kind: str) -> None:
        text = node.get(key)
        if not isinstance(text, str) or not text.strip():
            return
        whole = self._add(atoms, path + (key,), kind, parent)
        segments = split_sentences(text)
        if len(segments) > 1:  # a lone sentence would just duplicate its parent
            for i, span in enumerate(segments):
                self._add(atoms, path + (key, i), kind + "_sentence", whole, span)

    def _node(self, atoms, node: dict, path: tuple, parent: Atom | None) -> None:
        """Atoms of one schema node: a parameter, an array's items, or the parameters object itself."""
        self._text(atoms, node, path, parent, "description", "param_description")
        if isinstance(node.get("enum"), list) and node["enum"]:
            whole = self._add(atoms, path + ("enum",), "enum", parent)
            if len(node["enum"]) > 1:
                for i in range(len(node["enum"])):
                    self._add(atoms, path + ("enum", i), "enum_value", whole)
        if "default" in node:
            self._add(atoms, path + ("default",), "default", parent)
        props = node.get("properties")
        if isinstance(props, dict):
            required = node.get("required") if isinstance(node.get("required"), list) else []
            for key, sub in props.items():
                if not isinstance(sub, dict):
                    continue
                owner = parent
                if key not in required:
                    owner = self._add(atoms, path + ("properties", key), "optional_property", parent)
                self._node(atoms, sub, path + ("properties", key), owner)
        if isinstance(node.get("items"), dict):
            self._node(atoms, node["items"], path + ("items",), parent)
