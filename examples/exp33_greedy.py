"""Exp 33 analysis: iterative greedy deletion (`vgc_greedy@τ`) against the independent rule (`vgc@τ`) and `none`.

No model calls: reads runs/baselines/<model>/bfcl/{none,vgc@τ,vgc_greedy@τ}.jsonl and runs/vgc/<model>/greedy_stats.json.
BFCL, argument accuracy, Qwen 7B and Llama 8B. Per model and τ: accuracy and schema-token saving of both rules, and
the paired change greedy − none and greedy − independent (exact two-sided sign test on discordant tasks; Holm over
the 5 τ within a model and comparison).

    python3 examples/exp33_greedy.py   ->  runs/analysis/exp33_greedy.csv, .md
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.exp35_adaptive import RUNS, load
from examples.exp_toolqa import holm, sign_test
from vgc import HYPERPARAMETERS

MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0")
OUT = RUNS / "analysis"


def paired(table, ids, a, b):
    gained = sum(table[a][i][0] and not table[b][i][0] for i in ids)
    lost = sum(table[b][i][0] and not table[a][i][0] for i in ids)
    return gained, lost, sign_test(gained, lost)


def main():
    rows = []
    for model in MODELS:
        table, ids = load(model, "bfcl")
        stats = json.loads((RUNS / "vgc" / model / "greedy_stats.json").read_text(encoding="utf-8"))
        acc = lambda c: sum(table[c][i][0] for i in ids) / len(ids)
        saving = lambda c: 1 - sum(table[c][i][1] for i in ids) / sum(table["none"][i][1] for i in ids)
        group = []
        for tau in sorted(HYPERPARAMETERS.vgc_eval_taus, reverse=True):
            g, v = f"vgc_greedy@{tau:g}", f"vgc@{tau:g}"
            gn, ln, pn = paired(table, ids, g, "none")
            gv, lv, pv = paired(table, ids, g, v)
            s = stats["by_tau"][f"{tau:g}"]
            group.append({"model": model, "tau": tau, "n": len(ids), "none": round(acc("none"), 4),
                          "independent": round(acc(v), 4), "greedy": round(acc(g), 4),
                          "independent_saving": round(saving(v), 4), "greedy_saving": round(saving(g), 4),
                          "greedy_vs_none": round(acc(g) - acc("none"), 4), "gained_vs_none": gn, "lost_vs_none": ln,
                          "p_vs_none": pn, "greedy_vs_independent": round(acc(g) - acc(v), 4),
                          "gained_vs_independent": gv, "lost_vs_independent": lv, "p_vs_independent": pv,
                          "tools_same_schema": s["tools_same_schema"], "tools_greedy_keeps_more": s["tools_greedy_keeps_more"],
                          "tools_greedy_keeps_less": s["tools_greedy_keeps_less"]})
        for key in ("p_vs_none", "p_vs_independent"):
            for r, p in zip(group, holm([r[key] for r in group])):
                r[key + "_holm"] = round(p, 4)
                r[key] = round(r[key], 4)
        rows += group
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "exp33_greedy.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Exp 33: iterative greedy deletion against the independent rule (BFCL, argument accuracy)", "",
             "Savings are task-weighted schema tokens. p: exact sign test, Holm over the 5 τ per model.", "",
             "| model | τ | none | vgc@τ (saving) | vgc_greedy@τ (saving) | greedy − none (+/−, Holm p) | greedy − independent (+/−, Holm p) | tools same / greedy keeps more / less |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['model'].split('_')[0]} | {r['tau']:g} | {r['none']:.3f} | {r['independent']:.3f} ({r['independent_saving']:.1%}) | "
                     f"{r['greedy']:.3f} ({r['greedy_saving']:.1%}) | {r['greedy_vs_none']:+.3f} ({r['gained_vs_none']}/{r['lost_vs_none']}, "
                     f"{r['p_vs_none_holm']}) | {r['greedy_vs_independent']:+.3f} ({r['gained_vs_independent']}/{r['lost_vs_independent']}, "
                     f"{r['p_vs_independent_holm']}) | {r['tools_same_schema']} / {r['tools_greedy_keeps_more']} / {r['tools_greedy_keeps_less']} |")
    (OUT / "exp33_greedy.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
