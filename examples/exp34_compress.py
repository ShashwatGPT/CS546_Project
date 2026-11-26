"""Exp 34 analysis: verifier-guided compression (`vgc_ll@τ` compresses each description at the most aggressive
LLMLingua-2 rate whose expansion passes τ; `vgc_lld@τ` also deletes a description whose deletion score passes τ).

No model calls. MetaTool (selection), BFCL (arguments), RoTBench (cf); Qwen 7B and Llama 8B. Per model, dataset and
condition: accuracy, schema-token saving, the paired change against `none` (exact two-sided sign test, Holm over the
4 conditions of a model x dataset), and LLMLingua-2's accuracy change at the same saving, INTERPOLATED linearly
between the LLMLingua-2 rates measured on either side (none counts as saving 0); blank outside their range.
EASYTOOL and the nearest plain VGC conditions are listed for reference.

    python3 examples/exp34_compress.py   ->  runs/analysis/exp34_compress.csv, .md
"""
from __future__ import annotations

import csv
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.exp35_adaptive import RUNS, load
from examples.exp_toolqa import holm, sign_test

MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0")
DATASETS = ("metatool", "bfcl", "rotbench")
OURS = ("vgc_ll@0.8", "vgc_ll@0.5", "vgc_lld@0.8", "vgc_lld@0.5")
REFERENCE = ("easytool", "vgc_kind_b", "vgc_text@0.8", "vgc@0.8", "vgc@0.5", "no_desc")
OUT = RUNS / "analysis"


def main():
    rows = []
    for dataset in DATASETS:
        for model in MODELS:
            table, ids = load(model, dataset)
            acc = lambda c: sum(table[c][i][0] for i in ids) / len(ids)
            saving = lambda c: 1 - sum(table[c][i][1] for i in ids) / sum(table["none"][i][1] for i in ids)
            curve = sorted([(0.0, 0.0)] + [(saving(c), acc(c) - acc("none")) for c in table if c.startswith("llmlingua2@")])

            def matched(s):
                for (s0, d0), (s1, d1) in zip(curve, curve[1:]):
                    if s0 <= s <= s1:
                        return d0 + (d1 - d0) * (s - s0) / (s1 - s0) if s1 > s0 else d0
                return None

            group = []
            for c in OURS + tuple(c for c in table if c.startswith("llmlingua2@")) + REFERENCE:
                if c not in table:
                    continue
                gained = sum(table[c][i][0] and not table["none"][i][0] for i in ids)
                lost = sum(table["none"][i][0] and not table[c][i][0] for i in ids)
                m = matched(saving(c)) if c in OURS else None
                group.append({"dataset": dataset, "model": model, "condition": c, "n": len(ids), "none": round(acc("none"), 4),
                              "accuracy": round(acc(c), 4), "delta_vs_none": round(acc(c) - acc("none"), 4),
                              "schema_saving": round(saving(c), 4), "gained": gained, "lost": lost,
                              "p": round(sign_test(gained, lost), 4), "p_holm": "",
                              "llmlingua2_delta_at_same_saving_interpolated": "" if m is None else round(m, 4),
                              "ours_minus_llmlingua2_interpolated": "" if m is None else round(acc(c) - acc("none") - m, 4)})
            ours = [g for g in group if g["condition"] in OURS]
            for g, p in zip(ours, holm([g["p"] for g in ours])):
                g["p_holm"] = round(p, 4)
            rows += group
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "exp34_compress.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Exp 34: verifier-guided compression", "",
             "LLMLingua-2 at the same saving is interpolated between its measured rates.", "",
             "| dataset | model | condition | Δ vs none | schema saving | +/− | Holm p | LLMLingua-2 Δ at same saving (interpolated) | ours − LLMLingua-2 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        f = lambda v: "" if v == "" else f"{v:+.3f}"
        lines.append(f"| {r['dataset']} | {r['model'].split('_')[0]} | {r['condition']} | {r['delta_vs_none']:+.3f} | "
                     f"{r['schema_saving']:.1%} | {r['gained']}/{r['lost']} | {r['p_holm']} | "
                     f"{f(r['llmlingua2_delta_at_same_saving_interpolated'])} | {f(r['ours_minus_llmlingua2_interpolated'])} |")
    (OUT / "exp34_compress.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
