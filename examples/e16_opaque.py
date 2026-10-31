"""E16 (TODOs.md): does VGC's effect depend on the tools' names? Paired tests on BFCL and MetaTool (main metrics).

`opaque_<condition>` replaces every tool name with tool_<k> (and the gold with it); `opaque_scrub_<condition>` also
replaces the name inside the tool's own descriptions (plain `opaque` leaves it there, so the name leaks).

runs/baselines/e16_opaque.csv, per model, dataset and variant (opaque, opaque_scrub):
    names     <variant>_none against none: what hiding the names costs, uncompressed (McNemar)
    drop      for each τ, the compression drop with opaque names (<variant>_vgc@τ - <variant>_none) against the drop
              with real names (vgc@τ - none): per task a difference of differences, paired bootstrap and sign-flip p.
              Holm's correction over these rows (2 models x 2 datasets x 2 variants x 3 τ) as one family. A negative
              diff means VGC costs more when the names are hidden. Savings are each arm against its own none; the two
              are listed, and `saving_flag` marks a gap over 1 pp (the drops are then at different savings).

Tasks are paired by id over the four (or two) files of a row. Standard library only.

    python3 examples/e16_opaque.py
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MODELS, RUNS, SAMPLES, SEED, TAUS, compare, holm, load_rows, outcome, saving, \
    sign_flip_p, write
from vgc import stats

DATASETS = {"metatool": "selection", "bfcl": "arguments"}
VARIANTS = ("opaque", "opaque_scrub")
FIELDS = ["model", "dataset", "metric", "variant", "contrast", "tau", "saving_named", "saving_opaque", "acc_none",
          "acc_named", "acc_opaque_none", "acc_opaque", "drop_named", "drop_opaque", "n", "diff", "ci_lo", "ci_hi",
          "test", "p", "p_holm", "saving_flag"]


def mean(xs):
    return sum(xs) / len(xs)


def e16(runs, missing):
    out = []
    for model in MODELS:
        for dataset, metric in DATASETS.items():
            none = load_rows(runs, model, dataset, "none")
            for variant in VARIANTS:
                onone = load_rows(runs, model, dataset, f"{variant}_none")
                if none is None or onone is None:
                    missing.append(f"{model} {dataset} {variant}_none")
                    continue
                ids = sorted(set(none) & set(onone))
                a, b = outcome(onone, metric, ids), outcome(none, metric, ids)
                diff, lo, hi, test, p = compare(a, b, binary=True)
                out.append({"model": model, "dataset": dataset, "metric": metric, "variant": variant,
                            "contrast": "names", "tau": "", "acc_none": mean(b), "acc_opaque_none": mean(a),
                            "n": len(ids), "diff": diff, "ci_lo": lo, "ci_hi": hi, "test": test, "p": p})
                for tau in TAUS:
                    named = load_rows(runs, model, dataset, f"vgc@{tau}")
                    opaque = load_rows(runs, model, dataset, f"{variant}_vgc@{tau}")
                    if named is None or opaque is None:
                        missing.append(f"{model} {dataset} {variant} τ={tau}")
                        continue
                    ids = sorted(set(none) & set(onone) & set(named) & set(opaque))
                    xn, xv, xo, xov = (outcome(r, metric, ids) for r in (none, named, onone, opaque))
                    dn = [v - n for v, n in zip(xv, xn)]
                    do = [v - n for v, n in zip(xov, xo)]
                    lo, hi = stats.paired_delta_ci(do, dn, samples=SAMPLES, seed=SEED)
                    sn, so = saving(named, none, ids), saving(opaque, onone, ids)
                    out.append({"model": model, "dataset": dataset, "metric": metric, "variant": variant,
                                "contrast": "drop", "tau": tau, "saving_named": sn, "saving_opaque": so,
                                "acc_none": mean(xn), "acc_named": mean(xv), "acc_opaque_none": mean(xo),
                                "acc_opaque": mean(xov), "drop_named": mean(dn), "drop_opaque": mean(do),
                                "n": len(ids), "diff": mean(do) - mean(dn), "ci_lo": lo, "ci_hi": hi,
                                "test": "sign_flip", "p": sign_flip_p([o - n for o, n in zip(do, dn)]),
                                "saving_flag": int(abs(sn - so) > 0.01)})
    drops = [r for r in out if r["contrast"] == "drop"]
    for r, q in zip(drops, holm([r["p"] for r in drops])):
        r["p_holm"] = q
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    missing = []
    rows = e16(args.runs, missing)
    write(rows, FIELDS, args.runs / "baselines/e16_opaque.csv")
    print(f"E16: {len(rows)} rows")
    for r in rows:
        tail = (f"names: none {r['acc_none']:.3f} -> opaque {r['acc_opaque_none']:.3f}" if r["contrast"] == "names" else
                f"τ={r['tau']:<4g} drop named {r['drop_named']:+.3f} (save {r['saving_named']:.3f}) opaque "
                f"{r['drop_opaque']:+.3f} (save {r['saving_opaque']:.3f})")
        print(f"  {r['model'][:5]} {r['dataset']:8} {r['variant']:12} {tail} diff {r['diff']:+.3f} "
              f"[{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p {r['p']:.3g}"
              + (f" holm {r['p_holm']:.3g}" if "p_holm" in r else "") + (" SAVING GAP" if r.get("saving_flag") else ""))
    for line in missing:
        print(f"  skipped {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
