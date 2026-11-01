"""E11 (TODOs.md): judge scores averaged over 3 sampled judgements (temperature 0.7), then the τ sweep rerun.

vgc_k3@τ is vgc@τ built on runs/vgc/<model>/scores_k3.jsonl (the mean of 3 samples by the same judge) instead of the
single greedy judgement. The question is whether the τ grid, which collapses to about three distinct savings with
greedy scores, spreads out, and whether accuracy at a given saving changes.

runs/baselines/e11_k3.csv, per model, dataset (metatool, bfcl, rotbench; main metric) and τ in {0.95, 0.9, 0.8, 0.7, 0.5}:
    same_tau  vgc_k3@τ against vgc@τ (McNemar); both savings listed
    matched   vgc_k3@τ against the model's own vgc curve interpolated at vgc_k3's saving, as E13 in
              examples/e18_paired.py; Holm over the matched rows. interpolated = 1 marks an interpolated reference.
runs/baselines/e11_k3_savings.csv: per model and dataset, the saving of vgc@τ and vgc_k3@τ at every τ, and the number of
distinct savings (rounded to 0.1 pp) on each grid.

Standard library only.

    python3 examples/e11_k3.py
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MAIN, MODELS, RUNS, compare, holm, load_rows, matched, outcome, saving, write

DATASETS = ("metatool", "bfcl", "rotbench")
TAUS = (0.95, 0.9, 0.8, 0.7, 0.5)
FIELDS = ["model", "dataset", "metric", "tau", "contrast", "arm", "ref", "saving_arm", "saving_ref", "acc_arm",
          "acc_ref", "weight", "n", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm", "interpolated"]
SAVING_FIELDS = ["model", "dataset", "grid", "distinct"] + [f"saving@{t:g}" for t in TAUS]


def e11(runs, missing):
    out, grids = [], []
    for model in MODELS:
        for dataset in DATASETS:
            metric = MAIN[dataset]
            none = load_rows(runs, model, dataset, "none")
            savings = {"vgc": {}, "vgc_k3": {}}
            for tau in TAUS:
                arm_name, ref_name = f"vgc_k3@{tau:g}", f"vgc@{tau:g}"
                arm, ref = load_rows(runs, model, dataset, arm_name), load_rows(runs, model, dataset, ref_name)
                if none is None or arm is None or ref is None:
                    missing.append(f"{model} {dataset} {arm_name}")
                    continue
                base = {"model": model, "dataset": dataset, "metric": metric, "tau": tau, "arm": arm_name}
                ids = sorted(set(none) & set(arm) & set(ref))
                a, b = outcome(arm, metric, ids), outcome(ref, metric, ids)
                diff, lo, hi, test, p = compare(a, b, binary=True)
                sa, sr = saving(arm, none, ids), saving(ref, none, ids)
                savings["vgc_k3"][tau], savings["vgc"][tau] = sa, sr
                out.append({**base, "contrast": "same_tau", "ref": ref_name, "saving_arm": sa, "saving_ref": sr,
                            "acc_arm": sum(a) / len(ids), "acc_ref": sum(b) / len(ids), "n": len(ids), "diff": diff,
                            "ci_lo": lo, "ci_hi": hi, "test": test, "p": p, "interpolated": 0})
                row = matched(runs, model, dataset, metric, arm_name, arm, "vgc", missing)
                if row:
                    out.append({**base, "contrast": "matched", "ref": f"{row['own_lower']}..{row['own_upper']}",
                                "saving_arm": row["saving_arm"], "saving_ref": row["saving_arm"],
                                "acc_arm": row["acc_arm"], "acc_ref": row["acc_own_interp"], "weight": row["weight"],
                                "n": row["n"], "diff": row["diff"], "ci_lo": row["ci_lo"], "ci_hi": row["ci_hi"],
                                "test": row["test"], "p": row["p"], "interpolated": row["interpolated"]})
            for grid, by_tau in savings.items():
                if by_tau:
                    grids.append({"model": model, "dataset": dataset, "grid": grid,
                                  "distinct": len({round(s, 3) for s in by_tau.values()}),
                                  **{f"saving@{t:g}": s for t, s in by_tau.items()}})
    rows = [r for r in out if r["contrast"] == "matched"]
    for r, q in zip(rows, holm([r["p"] for r in rows])):
        r["p_holm"] = q
    return out, grids


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    missing = []
    rows, grids = e11(args.runs, missing)
    write(rows, FIELDS, args.runs / "baselines/e11_k3.csv")
    write(grids, SAVING_FIELDS, args.runs / "baselines/e11_k3_savings.csv")
    print(f"E11: {len(rows)} rows (matched references interpolated where interpolated=1)")
    for g in grids:
        print(f"  {g['model'][:5]} {g['dataset']:8} {g['grid']:6} distinct {g['distinct']} "
              + " ".join(f"{g.get(f'saving@{t:g}', float('nan')):.3f}" for t in TAUS))
    for r in rows:
        print(f"  {r['model'][:5]} {r['dataset']:8} {r['arm']:12} {r['contrast']:8} save {r['saving_arm']:.3f} vs "
              f"{r['saving_ref']:.3f} acc {r['acc_arm']:.3f} vs {r['acc_ref']:.3f} diff {r['diff']:+.3f} "
              f"[{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p {r['p']:.3g}"
              + (f" holm {r['p_holm']:.3g}" if "p_holm" in r else "") + (" interp" if r["interpolated"] else ""))
    for line in missing:
        print(f"  skipped {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
