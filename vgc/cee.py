"""VGC-CEE component 1: a behavioural verifier that asks whether the model still makes the same call, not whether it
can rewrite the hidden text (AnalysisVGC Section 10, 2026-11-15; renamed from VGC-B).

For each tool the target model writes Q synthetic user requests from the full schema, then answers each one with the
full schema in the benchmark's own prompt: those answers, parsed to a canonical call, are the reference. Hiding a set
of atoms and replaying the same requests gives that set's harm: the share of requests whose parsed call differs from
the reference (exact match, no judge). Requests whose reference does not parse are dropped as uninformative.

Harm is estimated per atom by adaptive group testing over the eligible atoms (vgc_kind_b's kinds: tool and parameter
descriptions; enums, defaults and optional properties are never deleted, as in kind-aware VGC):

    test the whole eligible set; if it changes no call, every atom in it has harm 0 (jointly, the strongest result);
    otherwise split it in two and test each half, down to single atoms, whose harm is their own test.

Coarse atoms (a whole description) are tested first; the sentences of a coarse atom with harm > 0 are then tested on
their own, so a description that cannot go as a whole can still lose a sentence. Atoms inside a group that passed
inherit harm 0 from that group.

The deletion order for `vgccee@s` is lowest harm per token first (ties: more tokens first, then path), applied under
VGC's parent/child rules and matched to the dataset's saving s, as budget-matched VGC (vgcs_*@s) is. Standard library
only; the model is injected as a `calls(tools) -> [canonical call or None]` function.
"""
from __future__ import annotations

import json
import re
from typing import Callable, Dict, List, Optional, Sequence

from .benchmarks import extract_json, rotbench_action

ELIGIBLE_KINDS = ("description", "description_sentence", "param_description", "param_description_sentence")
DEFAULT_REQUESTS = 8
MIN_INFORMATIVE = 2  # fewer informative requests than this: the tool is untestable, every atom is kept (harm 1)

REQUEST_PROMPT = """\
Here is one tool an assistant can call, as JSON:
{tool}

Write {q} different, realistic requests a user might send that this tool should handle. Write each one in plain \
language, the way a person would type it to an assistant: never a function call, JSON or code. Vary the wording and, \
where the tool takes arguments, the values (use concrete values, not placeholders). Each request must be answerable \
with this tool alone.

Reply with only a JSON list of {q} strings. Do not add any other text."""


def request_prompt(tool: dict, q: int = DEFAULT_REQUESTS) -> str:
    return REQUEST_PROMPT.format(tool=json.dumps(tool, ensure_ascii=False), q=q)


def looks_like_call(text: str, name: str) -> bool:
    """A "request" that is really a call (the tool name next to an argument bracket, or JSON) gives the answer away."""
    t = text.strip().strip('"')
    return t.startswith(("{", "[")) or bool(re.search(re.escape(name) + r"\s*[({]", t))


def parse_requests(reply: str, q: int = DEFAULT_REQUESTS, name: str = "") -> List[str]:
    """The first q distinct non-empty plain-language strings of the reply's JSON list (fewer if the model wrote
    fewer); strings that look like a call to `name` are dropped."""
    value = extract_json(reply)
    if isinstance(value, dict):  # {"requests": [...]}
        value = next((v for v in value.values() if isinstance(v, list)), None)
    out = []
    for item in value if isinstance(value, list) else []:
        if isinstance(item, dict):  # [{"request": "..."}]
            item = next((v for v in item.values() if isinstance(v, str)), None)
        if isinstance(item, str) and item.strip() and item.strip() not in out and not looks_like_call(item, name):
            out.append(item.strip())
    return out[:q]


def canonical_call(dataset: str, reply: str) -> Optional[str]:
    """A canonical string for the call in `reply`, so two replies make the same call iff the strings are equal;
    None if the reply makes no parseable call. MetaTool: the tool name. BFCL: the list of {name, arguments}.
    RoTBench: the action and its input."""
    if dataset == "metatool":
        value = extract_json(reply)
        name = value.get("tool") if isinstance(value, dict) else None
        return name if isinstance(name, str) else None
    if dataset == "bfcl":
        value = extract_json(reply)
        if isinstance(value, dict):
            value = [value]
        if not isinstance(value, list) or not value:
            return None
        calls = []
        for call in value:
            if not isinstance(call, dict) or not isinstance(call.get("name"), str):
                return None
            calls.append({"name": call["name"], "arguments": call.get("arguments") or {}})
        return json.dumps(calls, sort_keys=True, ensure_ascii=False)
    action, arguments = rotbench_action(reply)
    if action is None or arguments is None:
        return None
    return json.dumps([action, arguments], sort_keys=True, ensure_ascii=False)


def harm(reference: Sequence[Optional[str]], calls: Sequence[Optional[str]]) -> float:
    """Share of informative requests (reference parsed) whose call changed; 0 if none is informative."""
    pairs = [(r, c) for r, c in zip(reference, calls) if r is not None]
    return sum(r != c for r, c in pairs) / len(pairs) if pairs else 0.0


def group_test(atoms: List, test: Callable[[List], float], log: List[dict]) -> Dict:
    """{atom: harm} by adaptive splitting: a group with harm 0 gives all its atoms 0, a single atom its own harm.
    `test(group)` returns the harm of deleting `group` together; every test is appended to `log`."""
    out = {}

    def visit(group):
        h = test(group)
        log.append({"atoms": [repr_atom(a) for a in group], "harm": h})
        if h == 0 or len(group) == 1:
            for a in group:
                out[a] = h
            return
        mid = len(group) // 2
        visit(group[:mid])
        visit(group[mid:])

    if atoms:
        visit(list(atoms))
    return out


def repr_atom(atom) -> list:
    return [list(atom.path), atom.kind]


def atom_harms(atoms: Sequence, test: Callable[[List], float], log: List[dict]) -> Dict:
    """Harm of every eligible atom: coarse atoms by group testing, then the children of coarse atoms with harm > 0.
    A child of a coarse atom with harm 0 inherits 0 (deleting the whole parent changed no call)."""
    eligible = sorted((a for a in atoms if a.kind in ELIGIBLE_KINDS), key=lambda a: (repr(a.path), a.kind))
    paths = {a.path for a in eligible}
    coarse = [a for a in eligible if a.parent is None or a.parent not in paths]
    out = group_test(coarse, test, log)
    for parent in coarse:
        kids = [a for a in eligible if a.parent == parent.path]
        if not kids:
            continue
        if out[parent] == 0:
            out.update({k: 0.0 for k in kids})
        else:
            out.update(group_test(kids, test, log))
    return out


def deletion_order(harms: Dict, tokens: Callable) -> List:
    """Atoms by harm per token, lowest first; ties by more tokens first, then path. `tokens(atom)` > 0."""
    return sorted(harms, key=lambda a: (harms[a] / max(tokens(a), 1), -tokens(a), repr(a.path), a.kind))
