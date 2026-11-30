"""Baseline compressors from the paper (Section 5): truncation to the first or last k tokens, and LLMLingua-2.

Every baseline edits the same free text: the tool description and each parameter description, recursively. The call
contract (name, property keys, types, required, enums, defaults) is never touched, so baselines and VGC compete on the
same deletable content and every compressed schema still describes the same valid calls. `ratio` is the share of
tokens kept in each field; a field compressed to nothing loses its `description` key.

Conditions are named `none`, `first@r`, `last@r`, `llmlingua2@r` and `no_desc` (every description removed, the lower
bound of description compression). `vgc@τ` is the method itself, evaluated through the same runner: its compressed
schemas come from examples/score_vgc.py, keyed by the original schema's fingerprint. `vgc_text@τ` is VGC restricted to
the free text the baselines edit (`VGC_TEXT_KINDS`), so it leaves enums, defaults and optional properties intact. `drop_<kind>` is
the RQ1 ablation: every atom of one kind deleted with no τ gate (`drop_enum` takes the enum values with it). Truncation counts tokens with an injected tokenizer; LLMLingua-2 is injected as a
`text, ratio -> text` function, so this module needs no third-party packages.
"""
from __future__ import annotations

import copy
from typing import Callable, Dict, Iterable, List, Protocol, Sequence

from .config import HYPERPARAMETERS
from .tool_schema import ToolSchema

TextMap = Callable[[str], str]
VGC_METHODS = ("vgc", "vgc_text")
VGC_TEXT_KINDS = frozenset({"description", "description_sentence", "param_description", "param_description_sentence"})
DROP_KINDS = ("description", "param_description", "optional_property", "enum", "default")
# Tier-1 controls (examples/build_tier1.py): random@τ_s<k>, inverse@τ, xfer_vgc@τ, xfer_vgc_text@τ, vgc_kind_a/_b.
TIER1_METHODS = ("random", "inverse", "xfer_vgc", "xfer_vgc_text", "vgc_kind")
# E14: hist_vgc@τ / hist_vgc_text@τ leave the schemas of tools called in the task's history uncompressed (per task, so
# examples/run_baselines.py applies them; the rest come from the vgc@τ / vgc_text@τ tables).
HIST_METHODS = ("hist_vgc", "hist_vgc_text")
# VGC from other score files (examples/build_tier1.py): E15b, the Llama-3.3-70B judge; E11, the mean of 3 sampled judgements.
ALT_SCORE_METHODS = ("vgc_j70b", "vgc_text_j70b", "vgc_k3", "vgc_contrast")  # E13: vgc_contrast, MetaTool
# E21 (examples/build_e21_kinds.py): `vgc_keepstruct@τ`, VGC that never deletes the structural atoms (STRUCT_KINDS; the
# atomizer has no type atoms, so types are never deleted anyway).
E21_METHODS = ("vgc_keepstruct", "vgc_greedy", "vgc_ll", "vgc_lld")
# Next round (2026-11-15, examples/build_next_round.py): Exp 6 budget-matched VGC `vgcs_text@s` / `vgcs_kind_b@s` (atoms
# deleted in score order, or in order of score minus the kind's vgc_kind_b threshold, until the dataset's schema saving
# is s); Exp 7 `vgc_kind_d03/_d06/_d07` (vgc_kind with tool descriptions at τ 0.3/0.6/0.7, parameter descriptions 0.9);
# Exp 9 `easytool_last@r` (the EASYTOOL rewrite, then last-k); Exp 13 `vgc_kind_b_dropopt` (vgc_kind_b plus every
# optional property); Exp 14 `random_ns@τ_s<k>` (random deletion of non-structural atoms at vgc_keepstruct@τ's saving).
NEXT_METHODS = ("vgcs_text", "vgcs_kind_b", "easytool_last", "random_ns", "vgc_cn",  # vgc_cn@τ: Exp 15, clean-name rebuild
                "vgccee")  # vgccee@s: VGC-CEE (rule-only behavioural verifier, examples/build_cee.py), Exp 16
NEXT_KINDS = ("vgc_kind_d03", "vgc_kind_d06", "vgc_kind_d07", "vgc_kind_b_dropopt",
              # Exp 18-19, VGC-CEE (rule-only) on top of vgc_kind_b (examples/build_rule_only.py)
              "vgc_kind_b_slimopt", "vgc_kind_b_rmopt", "vgc_kind_b_fmt", "vgc_kind_b_short",
              # AnalysisVGC 10c / HANDOFF 3c (examples/build_next.py): Exp 43 protect, Exp 44 criterion, Exp 45
              # within-family transfer, Exp 49 VGC-Adapt curve
              "vgc_kind_b_protect", "nbr_rewrite", "vgc_crit", "xq14_vgc08", "xq14_kindb", "xq32_vgc08", "xq32_kindb",
              "xl70_vgc08", "xl70_kindb", "adapt_t095", "adapt_t09", "adapt_t08", "adapt_t07", "adapt_t05",
              # Exp 42b Graph-VGC (examples/solve_exp42.py): exact per-tool optimum at 10/20/30% saved, arborescence
              "graph_ilp_h10", "graph_ilp_h20", "graph_ilp_h30", "graph_arb")
STRUCT_KINDS = frozenset({"enum", "enum_value", "default"})
# E24: `easytool`, descriptions rewritten by the target model (a fingerprint table, examples/build_tier1.py), and
# `selective_context@r`, a text table like the other baselines (examples/build_selective_context.py).
# Tier 3, per-task views in examples/run_baselines.py: E16 `opaque_<condition>` (tool names replaced by tool_<k> in the
# schemas and the gold), E22 `bm25top<k>` / `bm25top<k>_<condition>` (only the k tools BM25 ranks highest for the query).
# `opaque_scrub_<condition>` also replaces the tool's name inside its own descriptions; `dense<k>[_<condition>]`
# retrieves with BAAI/bge-small-en-v1.5 (examples/build_dense_retrieval.py) instead of BM25.
VIEW_METHODS = ("opaque", "opaque_scrub", "bm25top", "dense")
TABLE_METHODS = (VGC_METHODS + ("drop",) + TIER1_METHODS + HIST_METHODS + ALT_SCORE_METHODS + ("easytool",)
                 + VIEW_METHODS + E21_METHODS + NEXT_METHODS)  # conditions whose schemas come from a {condition: {fingerprint: schema}} table


class Tokenizer(Protocol):
    def encode(self, text: str) -> List[int]: ...
    def decode(self, ids: Sequence[int]) -> str: ...


def conditions(ratios: Iterable[float] = HYPERPARAMETERS.baseline_ratios) -> List[str]:
    """Every baseline condition, from no compression to no descriptions."""
    ratios = list(ratios)
    return (["none"] + [f"{method}@{r:g}" for method in ("first", "last", "llmlingua2") for r in ratios] + ["no_desc"])


def vgc_conditions(taus: Iterable[float] = HYPERPARAMETERS.vgc_eval_taus, methods: Iterable[str] = VGC_METHODS) -> List[str]:
    """VGC (and its text-only variant) at each threshold, from conservative to aggressive."""
    taus = list(taus)
    return [f"{method}@{tau:g}" for method in methods for tau in taus]


def drop_conditions(kinds: Iterable[str] = DROP_KINDS) -> List[str]:
    """The RQ1 ablations: one condition per atom kind, deleting every atom of that kind."""
    return [f"drop_{kind}" for kind in kinds]


def parse_condition(name: str):
    """`first@0.5` -> ("first", 0.5); `none` and `no_desc` carry ratio 1 and 0; `vgc@0.8` carries its threshold."""
    if name == "none":
        return "none", 1.0
    if name == "no_desc":
        return "no_desc", 0.0
    if name.startswith("drop_"):
        if name[len("drop_"):] not in DROP_KINDS:
            raise ValueError(f"Unknown ablation: {name!r}")
        return "drop", 0.0
    if name in ("vgc_kind_a", "vgc_kind_b") + NEXT_KINDS:
        return "vgc_kind", 0.0
    if name == "easytool":
        return "easytool", 1.0
    if name.startswith("opaque_scrub_"):
        return "opaque_scrub", parse_condition(name[len("opaque_scrub_"):])[1]
    if name.startswith("opaque_"):
        return "opaque", parse_condition(name[len("opaque_"):])[1]
    if name.startswith(("bm25top", "dense")):
        method = "bm25top" if name.startswith("bm25top") else "dense"
        k, _, inner = name[len(method):].partition("_")
        if not k.isdigit():
            raise ValueError(f"Unknown baseline condition: {name!r}")
        if inner:
            parse_condition(inner)
        return method, float(k)
    method, _, ratio = name.partition("@")
    if method in ("random", "random_ns") and "_s" in ratio:  # random@0.8_s1: matched to vgc@0.8's saving, seed 1
        ratio, _, seed = ratio.partition("_s")
        if not seed.isdigit():
            raise ValueError(f"Unknown baseline condition: {name!r}")
    if method in VGC_METHODS + ("random", "inverse", "xfer_vgc", "xfer_vgc_text") + HIST_METHODS + ALT_SCORE_METHODS \
            + E21_METHODS + NEXT_METHODS and ratio:
        tau = float(ratio)
        if not 0 <= tau <= 1:
            raise ValueError("a VGC threshold must be in [0, 1]")
        return method, tau
    if method not in {"first", "last", "llmlingua2", "selective_context"} or not ratio:
        raise ValueError(f"Unknown baseline condition: {name!r}")
    value = float(ratio)
    if not 0 < value < 1:
        raise ValueError("a baseline ratio must be between 0 and 1, exclusive")
    return method, value


def kept_tokens(n: int, ratio: float) -> int:
    """Tokens a truncation keeps: round(ratio * n), and at least one of a nonempty field."""
    return 0 if n == 0 else max(1, round(ratio * n))


def truncate(text: str, ratio: float, tokenizer: Tokenizer, keep: str = "first") -> str:
    """Keep the first or last share `ratio` of the tokens of `text`."""
    ids = tokenizer.encode(text)
    k = kept_tokens(len(ids), ratio)
    if k >= len(ids):
        return text
    return tokenizer.decode(ids[:k] if keep == "first" else ids[len(ids) - k:]).strip()


def descriptions(tool: dict) -> List[str]:
    """Every description string in a tool, in document order: the tool's own, then each property's, recursively."""
    found = []
    map_descriptions(tool, lambda text: found.append(text) or text)
    return found


def map_descriptions(tool: dict, fn: TextMap) -> dict:
    """A copy of `tool` with every description replaced by `fn(description)`; an empty result drops the key."""
    tool = copy.deepcopy(tool)

    def edit(node: dict) -> None:
        if isinstance(node.get("description"), str):
            text = fn(node["description"]).strip()
            if text:
                node["description"] = text
            else:
                del node["description"]

    def visit_property(prop) -> None:
        if not isinstance(prop, dict):
            return
        edit(prop)
        for child in (prop.get("properties") or {}).values():
            visit_property(child)
        if isinstance(prop.get("items"), dict):
            visit_property(prop["items"])

    edit(tool)
    params = tool.get("parameters")
    if isinstance(params, dict):
        for prop in (params.get("properties") or {}).values():
            visit_property(prop)
    return tool


def compressor_for(condition: str, tokenizer: Tokenizer | None = None,
                   lingua: Callable[[str, float], str] | None = None) -> TextMap:
    """The per-field text function for a condition."""
    method, ratio = parse_condition(condition)
    if method == "none":
        return lambda text: text
    if method == "no_desc":
        return lambda text: ""
    if method in {"first", "last"}:
        if tokenizer is None:
            raise ValueError("truncation needs a tokenizer")
        return lambda text: truncate(text, ratio, tokenizer, method)
    if lingua is None:
        raise ValueError("llmlingua2 needs a compressor function")
    return lambda text: lingua(text, ratio)


def apply_table(tool: dict, condition: str, table: Dict[str, Dict[str, str]]) -> dict:
    """Compress `tool` from a precomputed `{condition: {original text: compressed text}}` table.

    The table is what `examples/build_baselines.py` writes, so runs need neither a tokenizer nor LLMLingua-2. For
    `vgc@τ` the table is `{condition: {schema fingerprint: compressed schema}}` from examples/score_vgc.py.
    """
    method, _ = parse_condition(condition)
    if method == "none":
        return copy.deepcopy(tool)
    if method == "no_desc":
        return map_descriptions(tool, lambda text: "")
    if method in TABLE_METHODS:
        return copy.deepcopy(table[condition][ToolSchema(tool).fingerprint()])
    texts = table[condition]
    return map_descriptions(tool, lambda text: texts[text])
