"""E22 (TODOs.md): retrieval (BM25, dense) before the prompt, alone and with VGC, on MetaTool selection.

`bm25top<k>` and `dense<k>` keep the task's k best tools by BM25 over the query (examples/score_contrast.py) or by the
dense ranking in runs/text_baselines/dense_retrieval.json; `<retriever>_<condition>` also compresses those k schemas.
The retrieved set is rebuilt here exactly as examples/run_baselines.py builds it (task_view), so recall@k (the gold tool
is among the k) is per task.

runs/baselines/e22_retrieval.csv, per model:
    condition   every condition (none and each E22 arm): accuracy, mean schema tokens, saving against none, and for
                retrieval arms recall@k with accuracy on the tasks whose gold was retrieved (acc_hit) and on the rest
                (acc_miss). acc_hit separates the retriever's ceiling (recall) from what the model does with the set.
    vgc_added   each <retriever>_<condition> against the same retriever alone: paired diff, bootstrap interval and
                McNemar p on all tasks, the same diff on the hit tasks only (diff_hit), and the extra schema saving in
                tokens per task and in % (of the retriever alone's tokens, and as points of saving against none).
                Holm's correction over these rows as one family.
    vs_none     each retriever alone against none (diff, interval, McNemar p).

These are direct pairs at each arm's own saving (nothing interpolated). Standard library only (BM25 from
examples/score_contrast.py).

    python3 examples/e22_retrieval.py            # Qwen2.5-7B, Llama-3.1-8B
    python3 examples/e22_retrieval.py --scale    # Qwen2.5-14B, Qwen2.5-32B, Llama-3.3-70B: runs/baselines/e22_scale.csv
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import E21_REFS, MODELS, RUNS, SAMPLES, SEED, compare, holm, load_rows, outcome, write
from examples.run_baselines import task_view
from vgc import stats
from vgc.baselines import parse_condition
from vgc.benchmarks import load_tasks

ROOT = Path(__file__).resolve().parent.parent
RETRIEVERS = ("bm25top5", "bm25top10", "dense5", "dense10")
FIELDS = ["model", "kind", "condition", "ref", "k", "n", "acc", "acc_ref", "schema_tokens", "schema_tokens_ref",
          "saving_vs_none", "recall", "n_hit", "acc_hit", "acc_miss", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm",
          "diff_hit", "ci_hit_lo", "ci_hit_hi", "p_hit", "extra_tokens", "extra_saving_pct", "extra_saving_pts"]


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def retriever_of(condition):
    for r in sorted(RETRIEVERS, key=len, reverse=True):
        if condition == r or condition.startswith(r + "_"):
            return r
    return None


def hits(tasks, retriever):
    """{task id: gold among the retrieved tools} for a retriever (the rebuilt view's tool list)."""
    return {i: t.gold in {tool["name"] for tool in task_view(t, retriever, {})[0].tools} for i, t in tasks.items()}


def e22(runs, missing, models=MODELS):
    tasks = {t.id: t for t in load_tasks("metatool", ROOT / "data")}
    hit = {r: hits(tasks, r) for r in RETRIEVERS}
    out = []
    for model in models:
        folder = runs / "baselines" / model / "metatool"
        none = load_rows(runs, model, "metatool", "none")
        conditions = sorted(p.stem for p in folder.glob("*.jsonl") if retriever_of(p.stem))
        if none is None or not conditions:
            missing.append(f"{model}: none or E22 rows")
            continue
        arms = {c: load_rows(runs, model, "metatool", c) for c in conditions}
        ids = sorted(set(none).intersection(*arms.values()))
        tok = lambda rows: mean([rows[i]["schema_tokens"] for i in ids])
        x_none = outcome(none, "selection", ids)
        out.append({"model": model, "kind": "condition", "condition": "none", "n": len(ids), "acc": mean(x_none),
                    "schema_tokens": tok(none), "saving_vs_none": 0.0})
        for c in conditions:
            r = retriever_of(c)
            x = outcome(arms[c], "selection", ids)
            h = [hit[r][i] for i in ids]
            out.append({"model": model, "kind": "condition", "condition": c, "k": int(re.search(r"\d+$", r).group()),
                        "n": len(ids), "acc": mean(x), "schema_tokens": tok(arms[c]),
                        "saving_vs_none": 1 - tok(arms[c]) / tok(none), "recall": mean(h), "n_hit": sum(h),
                        "acc_hit": mean([v for v, y in zip(x, h) if y]),
                        "acc_miss": mean([v for v, y in zip(x, h) if not y])})
        for r in RETRIEVERS:
            if r not in arms:
                missing.append(f"{model} {r}")
                continue
            xr = outcome(arms[r], "selection", ids)
            diff, lo, hi, test, p = compare(xr, x_none, binary=True)
            out.append({"model": model, "kind": "vs_none", "condition": r, "ref": "none", "n": len(ids),
                        "acc": mean(xr), "acc_ref": mean(x_none), "schema_tokens": tok(arms[r]),
                        "schema_tokens_ref": tok(none), "diff": diff, "ci_lo": lo, "ci_hi": hi, "test": test, "p": p})
            hit_ids = [j for j, i in enumerate(ids) if hit[r][i]]
            for c in conditions:
                if c == r or retriever_of(c) != r:
                    continue
                parse_condition(c[len(r) + 1:])  # a known compression condition
                xc = outcome(arms[c], "selection", ids)
                diff, lo, hi, test, p = compare(xc, xr, binary=True)
                a, b = [xc[j] for j in hit_ids], [xr[j] for j in hit_ids]
                dh, hlo, hhi, _, ph = compare(a, b, binary=True)
                tr, tc = tok(arms[r]), tok(arms[c])
                out.append({"model": model, "kind": "vgc_added", "condition": c, "ref": r, "n": len(ids),
                            "acc": mean(xc), "acc_ref": mean(xr), "schema_tokens": tc, "schema_tokens_ref": tr,
                            "saving_vs_none": 1 - tc / tok(none), "n_hit": len(hit_ids), "diff": diff, "ci_lo": lo,
                            "ci_hi": hi, "test": test, "p": p, "diff_hit": dh, "ci_hit_lo": hlo, "ci_hit_hi": hhi,
                            "p_hit": ph, "extra_tokens": tr - tc, "extra_saving_pct": 1 - tc / tr,
                            "extra_saving_pts": (tr - tc) / tok(none)})
    added = [r for r in out if r["kind"] == "vgc_added"]
    for r, q in zip(added, holm([r["p"] for r in added])):
        r["p_holm"] = q
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    parser.add_argument("--scale", action="store_true",
                        help="Qwen2.5-14B, Qwen2.5-32B and Llama-3.3-70B instead, to runs/baselines/e22_scale.csv, with "
                             "Holm over these models only so the 7B/8B rows are unchanged")
    args = parser.parse_args(argv)
    missing = []
    rows = e22(args.runs, missing, models=tuple(E21_REFS) if args.scale else MODELS)
    write(rows, FIELDS, args.runs / ("baselines/e22_scale.csv" if args.scale else "baselines/e22_retrieval.csv"))
    print(f"E22{' at scale' if args.scale else ''}: {len(rows)} rows")
    for r in rows:
        head = f"  {r['model'][:5]} {r['kind']:9} {r['condition']:24}"
        if r["kind"] == "condition":
            print(head + f" acc {r['acc']:.3f} tokens {r['schema_tokens']:7.0f} save {r['saving_vs_none']:.3f}"
                  + (f" recall {r['recall']:.3f} acc_hit {r['acc_hit']:.3f} acc_miss {r['acc_miss']:.3f}"
                     if "recall" in r else ""))
        elif r["kind"] == "vs_none":
            print(head + f" vs none {r['acc']:.3f} vs {r['acc_ref']:.3f} diff {r['diff']:+.3f} "
                  f"[{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p {r['p']:.3g}")
        else:
            print(head + f" vs {r['ref']:9} {r['acc']:.3f} vs {r['acc_ref']:.3f} diff {r['diff']:+.3f} "
                  f"[{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p {r['p']:.3g} holm {r['p_holm']:.3g} | hit "
                  f"{r['diff_hit']:+.3f} [{r['ci_hit_lo']:+.3f}, {r['ci_hit_hi']:+.3f}] p {r['p_hit']:.3g} | extra "
                  f"{r['extra_tokens']:.0f} tok ({r['extra_saving_pct']:.1%} of retrieved, "
                  f"{r['extra_saving_pts']:.2%} pts of none)")
    for line in missing:
        print(f"  skipped {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
