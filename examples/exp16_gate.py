"""Exp 16 gate (AnalysisVGC Section 10.3): does VGC-CEE (component 1, `vgccee@s`) pass the pre-stated go/no-go rule?

Pairs, per model (Qwen2.5-7B, Llama-3.1-8B), dataset and Exp 6 budget s, `vgccee@s` against both budget-matched VGC
arms at the same s, `vgcs_kind_b@s` and `vgcs_text@s`, on each dataset's main metric (MetaTool selection, BFCL
arguments, RoTBench and noisy RoTBench content filling). Direct pairs on the same tasks at the same saving, nothing
interpolated; McNemar (examples/e18_paired.compare) with Holm's correction over every row of Exp 16 as one family.

The rule, fixed before the runs:
    PASS when no row has VGC-CEE significantly worse (diff < 0, Holm p < .05), and at least one dataset has a cell
    (model, s) where VGC-CEE is significantly better (diff > 0, Holm p < .05) than BOTH budget-matched arms.
    FAIL otherwise. INCOMPLETE when any of the 3 × 10 × 2 result files is missing (no verdict is printed as final).

runs/analysis/exp16_gate.csv, one row per (model, dataset, s, reference), and a last line `GATE: PASS|FAIL|INCOMPLETE`
on stdout (also in runs/analysis/exp16_gate.txt). Standard library only.

    python3 examples/exp16_gate.py
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MODELS, RUNS, compare, holm, load_rows, outcome, write

SAVINGS = {"rotbench": (0.11, 0.22, 0.33), "rotbench_noisy": (0.11, 0.22, 0.33), "metatool": (0.14, 0.29),
           "bfcl": (0.07, 0.13)}
METRIC = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
REFERENCES = ("vgcs_kind_b", "vgcs_text")
ALPHA = 0.05
FIELDS = ["model", "dataset", "metric", "s", "arm", "reference", "n", "acc_cee", "acc_ref", "diff", "ci_lo", "ci_hi",
          "test", "p", "p_holm", "verdict"]


def gate(runs):
    rows, missing = [], []
    for model in MODELS:
        for dataset, ss in SAVINGS.items():
            for s in ss:
                arm = f"vgccee@{s:g}"
                cee = load_rows(runs, model, dataset, arm)
                for ref in REFERENCES:
                    other = load_rows(runs, model, dataset, f"{ref}@{s:g}")
                    if cee is None or other is None:
                        missing.append(f"{model} {dataset} {arm} vs {ref}@{s:g}")
                        continue
                    ids = sorted(set(cee) & set(other))
                    a, b = outcome(cee, METRIC[dataset], ids), outcome(other, METRIC[dataset], ids)
                    diff, lo, hi, test, p = compare(a, b, binary=True)
                    rows.append({"model": model, "dataset": dataset, "metric": METRIC[dataset], "s": s, "arm": arm,
                                 "reference": f"{ref}@{s:g}", "n": len(ids), "acc_cee": sum(a) / len(a),
                                 "acc_ref": sum(b) / len(b), "diff": diff, "ci_lo": lo, "ci_hi": hi, "test": test,
                                 "p": p})
    for r, q in zip(rows, holm([r["p"] for r in rows])):
        r["p_holm"] = q
        r["verdict"] = ("worse" if r["diff"] < 0 and q < ALPHA else "better" if r["diff"] > 0 and q < ALPHA
                        else "level")
    worse = [r for r in rows if r["verdict"] == "worse"]
    cells = {}
    for r in rows:
        cells.setdefault((r["model"], r["dataset"], r["s"]), []).append(r["verdict"])
    better = sorted({d for (m, d, s), v in cells.items() if len(v) == len(REFERENCES) and all(x == "better" for x in v)})
    if missing:
        verdict = "INCOMPLETE"
    elif worse or not better:
        verdict = "FAIL"
    else:
        verdict = "PASS"
    return rows, missing, worse, better, verdict


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    rows, missing, worse, better, verdict = gate(args.runs)
    out = args.runs / "analysis"
    write(rows, FIELDS, out / "exp16_gate.csv")
    lines = [f"{len(rows)} rows; {len(missing)} pairs missing; {len(worse)} significantly worse; "
             f"datasets where VGC-CEE beats both arms in some cell: {', '.join(better) or 'none'}"]
    lines += [f"  worse: {r['model']} {r['dataset']} {r['arm']} vs {r['reference']} diff {r['diff']:+.3f} "
              f"Holm {r['p_holm']:.3g}" for r in worse]
    lines += [f"  missing: {m}" for m in missing[:10]] + ([f"  ... {len(missing) - 10} more"] if len(missing) > 10 else [])
    lines.append(f"GATE: {verdict}")
    (out / "exp16_gate.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
