"""Exp 22 (AnalysisVGC 10.3): a retrieval front-end followed by kind-aware VGC, on MetaTool selection.

`<retriever><k>_vgc_kind_b` (retriever in {bm25top, dense}, k in {3, 5, 10, 20}) keeps the k tools the retriever ranks
highest and compresses those with vgc_kind_b. Per model, retriever and k, three direct pairs on the same tasks:

    vs_retriever   against the same retriever alone: what compression adds after retrieval (the Holm family, 40 tests)
    vs_kind_b      against vgc_kind_b on the full tool list: what retrieval adds to compression
    vs_none        against the vanilla prompt

with accuracy, paired diff, bootstrap interval, McNemar p, mean schema tokens per prompt of both arms, the saving
against none, and for vs_retriever the tokens saved on top of retrieval. Nothing is interpolated: each arm sits at its
own saving. Standard library only.

    python3 examples/exp22_kindaware.py  ->  runs/analysis/exp22_kindaware.csv, exp22_kindaware.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import E21_REFS, MODELS, RUNS, compare, holm, load_rows, outcome, write
from vgc import stats

INNER = "vgc_kind_b"
RETRIEVERS = ("bm25top", "dense")
KS = (3, 5, 10, 20)
FIELDS = ["model", "retriever", "k", "comparison", "condition", "ref", "n", "acc", "acc_ref", "diff", "ci_lo", "ci_hi",
          "p", "p_holm", "schema_tokens", "schema_tokens_ref", "saving_vs_none", "saving_ref_vs_none",
          "extra_saving_pct"]


def mean(xs):
    return sum(xs) / len(xs)


def analyse(runs, missing, models):
    out = []
    for model in models:
        load = lambda c: load_rows(runs, model, "metatool", c)
        none, kind_b = load("none"), load(INNER)
        for r in RETRIEVERS:
            for k in KS:
                condition = f"{r}{k}_{INNER}"
                arm = load(condition)
                refs = {"vs_retriever": (f"{r}{k}", load(f"{r}{k}")), "vs_kind_b": (INNER, kind_b),
                        "vs_none": ("none", none)}
                if arm is None or none is None:
                    missing.append(f"{model} {condition}")
                    continue
                for comparison, (name, ref) in refs.items():
                    if ref is None:
                        missing.append(f"{model} {condition} {comparison}: no {name} rows")
                        continue
                    ids = sorted(set(arm) & set(ref) & set(none))
                    a, b = outcome(arm, "selection", ids), outcome(ref, "selection", ids)
                    diff, lo, hi, _, p = compare(a, b, binary=True)
                    tok = lambda rows: mean([rows[i]["schema_tokens"] for i in ids])
                    row = {"model": model, "retriever": r, "k": k, "comparison": comparison, "condition": condition,
                           "ref": name, "n": len(ids), "acc": mean(a), "acc_ref": mean(b), "diff": diff, "ci_lo": lo,
                           "ci_hi": hi, "p": p, "schema_tokens": tok(arm), "schema_tokens_ref": tok(ref),
                           "saving_vs_none": 1 - tok(arm) / tok(none), "saving_ref_vs_none": 1 - tok(ref) / tok(none)}
                    if comparison == "vs_retriever":
                        row["extra_saving_pct"] = 1 - tok(arm) / tok(ref)
                    out.append(row)
    family = [r for r in out if r["comparison"] == "vs_retriever"]
    for r, q in zip(family, holm([r["p"] for r in family])):
        r["p_holm"] = q
    return out


def main(argv=None):
    missing = []
    rows = analyse(RUNS, missing, MODELS + tuple(E21_REFS))
    out = RUNS / "analysis"
    out.mkdir(exist_ok=True)
    write(rows, FIELDS, out / "exp22_kindaware.csv")
    family = [r for r in rows if r["comparison"] == "vs_retriever"]
    worse = [r for r in family if r.get("p_holm", 1) < 0.05 and r["diff"] < 0]
    better = [r for r in family if r.get("p_holm", 1) < 0.05 and r["diff"] > 0]
    show = lambda rs: stats.to_markdown([{k: r.get(k, "") for k in ("model", "retriever", "k", "acc", "acc_ref", "diff",
                                                                    "ci_lo", "ci_hi", "p", "p_holm", "schema_tokens",
                                                                    "schema_tokens_ref", "extra_saving_pct",
                                                                    "saving_vs_none")} for r in rs]) if rs else "(none)"
    text = ["# Exp 22: retrieval, then kind-aware VGC (MetaTool selection)", "",
            f"{len(family)} of {len(MODELS + tuple(E21_REFS)) * len(RETRIEVERS) * len(KS)} cells against the same "
            f"retriever alone (Holm over these): {len(worse)} significantly worse, {len(better)} significantly better; "
            f"diff from {min((r['diff'] for r in family), default=0):+.3f} to "
            f"{max((r['diff'] for r in family), default=0):+.3f}, mean "
            f"{mean([r['diff'] for r in family]) if family else 0:+.4f}; mean tokens saved on top of retrieval "
            f"{mean([r['extra_saving_pct'] for r in family]) if family else 0:.1%}. Direct pairs, nothing interpolated. "
            "All rows (also against vgc_kind_b alone and none): exp22_kindaware.csv.", "",
            "## Against the same retriever alone", "", show(family), "",
            "## Against vgc_kind_b on the full tool list", "",
            show([r for r in rows if r["comparison"] == "vs_kind_b"]), ""]
    if missing:
        text += ["## Missing", ""] + [f"- {m}" for m in missing] + [""]
    (out / "exp22_kindaware.md").write_text("\n".join(text), encoding="utf-8")
    print(text[2])
    print(f"{len(rows)} rows, {len(missing)} missing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
