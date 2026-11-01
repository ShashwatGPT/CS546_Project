"""E15b (TODOs.md): do the VGC results hold with a stronger judge from another family (Llama-3.3-70B for the Qwen 4B)?

<method>_j70b@τ is <method>@τ (vgc, vgc_text) built on the 70B judge's scores (runs/vgc/<model>/scores_j70b.jsonl).
The judges' agreement on the atoms is in runs/vgc/judge_agreement.json; this script compares downstream accuracy.

runs/baselines/e15b_judge.csv, per model, dataset (metatool, bfcl, rotbench; main metric), method and τ:
    same_tau  <method>_j70b@τ against <method>@τ (McNemar). The 70B judge passes more atoms, so the two save
              different amounts; both savings are listed and this row alone does not separate judge from saving.
    matched   <method>_j70b@τ against the model's own <method> curve (the 4B judge's) interpolated at the j70b arm's
              saving, as E13 in examples/e18_paired.py. Holm's correction over the matched rows as one family. Rows
              with interpolated = 1 have an interpolated reference and should be quoted as such.

Arms whose saving falls outside the own curve are skipped and listed. Standard library only.

    python3 examples/e15b_judge.py
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MAIN, MODELS, RUNS, TAUS, compare, holm, load_rows, matched, outcome, saving, write

DATASETS = ("metatool", "bfcl", "rotbench")
METHODS = ("vgc", "vgc_text")
FIELDS = ["model", "dataset", "metric", "method", "tau", "contrast", "arm", "ref", "saving_arm", "saving_ref",
          "acc_arm", "acc_ref", "weight", "n", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm", "interpolated"]


def e15b(runs, missing):
    out = []
    for model in MODELS:
        for dataset in DATASETS:
            metric = MAIN[dataset]
            none = load_rows(runs, model, dataset, "none")
            for method in METHODS:
                for tau in TAUS:
                    arm_name, ref_name = f"{method}_j70b@{tau}", f"{method}@{tau}"
                    arm, ref = load_rows(runs, model, dataset, arm_name), load_rows(runs, model, dataset, ref_name)
                    if none is None or arm is None or ref is None:
                        missing.append(f"{model} {dataset} {arm_name}")
                        continue
                    base = {"model": model, "dataset": dataset, "metric": metric, "method": method, "tau": tau,
                            "arm": arm_name}
                    ids = sorted(set(none) & set(arm) & set(ref))
                    a, b = outcome(arm, metric, ids), outcome(ref, metric, ids)
                    diff, lo, hi, test, p = compare(a, b, binary=True)
                    out.append({**base, "contrast": "same_tau", "ref": ref_name, "saving_arm": saving(arm, none, ids),
                                "saving_ref": saving(ref, none, ids), "acc_arm": sum(a) / len(ids),
                                "acc_ref": sum(b) / len(ids), "n": len(ids), "diff": diff, "ci_lo": lo, "ci_hi": hi,
                                "test": test, "p": p, "interpolated": 0})
                    row = matched(runs, model, dataset, metric, arm_name, arm, method, missing)
                    if row:
                        out.append({**base, "contrast": "matched", "ref": f"{row['own_lower']}..{row['own_upper']}",
                                    "saving_arm": row["saving_arm"], "saving_ref": row["saving_arm"],
                                    "acc_arm": row["acc_arm"], "acc_ref": row["acc_own_interp"],
                                    "weight": row["weight"], "n": row["n"], "diff": row["diff"],
                                    "ci_lo": row["ci_lo"], "ci_hi": row["ci_hi"], "test": row["test"], "p": row["p"],
                                    "interpolated": row["interpolated"]})
    rows = [r for r in out if r["contrast"] == "matched"]
    for r, q in zip(rows, holm([r["p"] for r in rows])):
        r["p_holm"] = q
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    missing = []
    rows = e15b(args.runs, missing)
    write(rows, FIELDS, args.runs / "baselines/e15b_judge.csv")
    print(f"E15b: {len(rows)} rows (matched references interpolated where interpolated=1)")
    for r in rows:
        print(f"  {r['model'][:5]} {r['dataset']:8} {r['arm']:18} {r['contrast']:8} save {r['saving_arm']:.3f} vs "
              f"{r['saving_ref']:.3f} acc {r['acc_arm']:.3f} vs {r['acc_ref']:.3f} diff {r['diff']:+.3f} "
              f"[{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p {r['p']:.3g}"
              + (f" holm {r['p_holm']:.3g}" if "p_holm" in r else "") + (" interp" if r["interpolated"] else ""))
    for line in missing:
        print(f"  skipped {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
