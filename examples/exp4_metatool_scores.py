"""Exp 4 (AnalysisVGC 10.3, test D): distribution of the cached verifier scores, MetaTool first.

H5: on MetaTool, description atoms bunch between 0.5 and 0.8, so lowering τ from 0.8 to 0.5 deletes most of them at
once (the "saving cliff": no VGC point between ~5-14% and 31-44% saved). Reads runs/vgc/<model>/scores.jsonl (the
Qwen3.5-4B judge's scores, one line per unique tool, with the datasets it occurs in) and counts each atom once per
dataset it belongs to. For every model, dataset and atom kind (and "all"): n, the ten-bin histogram [0, .1), ..., [.9, 1],
the shares below .5, in [.5, .8), in [.8, .95) and ≥ .95, the mean, and the share of atoms scoring exactly a round
value (0.6, 0.7, 0.8, 0.85, 0.9: the judge's favourite outputs, which is why several τ give the same saving).
No test: a description of cached scores.

    python3 examples/exp4_metatool_scores.py   ->  runs/analysis/exp4_metatool_scores.csv, exp4_metatool_scores.md
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import RUNS, write

DATASETS = ("metatool", "bfcl", "rotbench", "rotbench_noisy")
BINS = [f"h{i / 10:.1f}" for i in range(10)]
FIELDS = ["model", "dataset", "kind", "n", "mean", "below_0.5", "in_0.5_0.8", "in_0.8_0.95", "at_least_0.95",
          "top_value", "top_value_share"] + BINS


def main():
    out = []
    models = sorted(p.name for p in (RUNS / "vgc").iterdir() if (p / "scores.jsonl").exists())
    for model in models:
        scores = defaultdict(list)  # (dataset, kind) -> scores
        with (RUNS / "vgc" / model / "scores.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                entry = json.loads(line)
                for dataset in entry.get("datasets", []):
                    for s in entry["scores"]:
                        scores[(dataset, s["atom"]["kind"])].append(float(s["score"]))
                        scores[(dataset, "all")].append(float(s["score"]))
        for (dataset, kind), xs in sorted(scores.items(), key=lambda kv: (DATASETS.index(kv[0][0])
                                                                           if kv[0][0] in DATASETS else 9, kv[0][1])):
            n = len(xs)
            hist = Counter(min(int(x * 10), 9) for x in xs)
            top, count = Counter(round(x, 3) for x in xs).most_common(1)[0]
            row = {"model": model, "dataset": dataset, "kind": kind, "n": n, "mean": sum(xs) / n,
                   "below_0.5": sum(x < .5 for x in xs) / n, "in_0.5_0.8": sum(.5 <= x < .8 for x in xs) / n,
                   "in_0.8_0.95": sum(.8 <= x < .95 for x in xs) / n, "at_least_0.95": sum(x >= .95 for x in xs) / n,
                   "top_value": top, "top_value_share": count / n}
            row.update({b: hist.get(i, 0) / n for i, b in enumerate(BINS)})
            out.append(row)
    path = RUNS / "analysis/exp4_metatool_scores.csv"
    write(out, FIELDS, path)
    lines = ["# Exp 4: verifier-score distribution (test D)", "",
             "Shares of atoms by score band, from runs/vgc/<model>/scores.jsonl. τ = 0.8 deletes the ≥ .8 bands; "
             "τ = 0.5 also deletes [.5, .8).", "",
             "| model | dataset | kind | n | mean | < .5 | [.5, .8) | [.8, .95) | ≥ .95 | most common score (share) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        if r["dataset"] not in DATASETS or (r["dataset"] != "metatool" and r["kind"] != "all"):
            continue
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['kind']} | {r['n']} | {r['mean']:.3f} | "
                     f"{r['below_0.5']:.2f} | {r['in_0.5_0.8']:.2f} | {r['in_0.8_0.95']:.2f} | {r['at_least_0.95']:.2f} | "
                     f"{r['top_value']:g} ({r['top_value_share']:.2f}) |")
    path.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
