"""Exp 13 (AnalysisVGC 10.3): do dropping optional properties and kind-aware VGC stack on RoTBench?

`vgc_kind_b_dropopt` is `vgc_kind_b`'s deletions plus every optional property. On RoTBench clean and noisy (content
filling) it is paired by task with `none`, with `vgc_kind_b` and with `drop_optional_property` (McNemar, bootstrap 95%
interval; direct, no interpolation). The `interaction` row is the combination's change from `none` minus the sum of the
two parts' changes, per task (sign-flip p, unadjusted): 0 means the two effects add. Holm over the combination-vs-part
rows (vs `vgc_kind_b`, vs `drop_optional_property`) as one family; the vs-`none` and interaction rows are reported
without it. A model without `drop_optional_property` on these datasets yet (Exp 11) gets the other rows only.

    python3 examples/exp13_dropopt_stack.py  ->  runs/analysis/exp13_dropopt_stack.csv, exp13_dropopt_stack.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import RUNS, compare, holm, load_rows, outcome, saving, write

DATASETS = ("rotbench", "rotbench_noisy")
ARM = "vgc_kind_b_dropopt"
PARTS = ("vgc_kind_b", "drop_optional_property")
FIELDS = ["model", "dataset", "metric", "comparison", "baseline", "n", "saving_arm", "saving_baseline", "acc_arm",
          "acc_baseline", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm"]


def exp13(runs):
    out, missing = [], []
    for folder in sorted(p for p in (runs / "baselines").iterdir() if p.is_dir()):
        model = folder.name
        for dataset in DATASETS:
            none, arm = load_rows(runs, model, dataset, "none"), load_rows(runs, model, dataset, ARM)
            if none is None or arm is None:
                missing.append(f"{model} {dataset} {ARM}")
                continue
            refs = {"none": none, **{p: load_rows(runs, model, dataset, p) for p in PARTS}}
            missing += [f"{model} {dataset} {p}" for p, rows in refs.items() if rows is None]
            for name, ref in refs.items():
                if ref is None:
                    continue
                ids = sorted(set(arm) & set(ref) & set(none))
                a, b = outcome(arm, "cf", ids), outcome(ref, "cf", ids)
                diff, lo, hi, test, p = compare(a, b, True)
                out.append({"model": model, "dataset": dataset, "metric": "cf",
                            "comparison": "vs_none" if name == "none" else "vs_part", "baseline": name, "n": len(ids),
                            "saving_arm": saving(arm, none, ids), "saving_baseline": saving(ref, none, ids),
                            "acc_arm": sum(a) / len(a), "acc_baseline": sum(b) / len(b), "diff": diff, "ci_lo": lo,
                            "ci_hi": hi, "test": test, "p": p, "p_holm": ""})
            if all(refs[p] is not None for p in PARTS):
                ids = sorted(set(arm).intersection(*refs.values()))
                o = {k: outcome(v, "cf", ids) for k, v in {**refs, ARM: arm}.items()}
                combined = [o[ARM][i] - o["none"][i] for i in range(len(ids))]
                additive = [o[PARTS[0]][i] + o[PARTS[1]][i] - 2 * o["none"][i] for i in range(len(ids))]
                diff, lo, hi, test, p = compare(combined, additive, False)
                out.append({"model": model, "dataset": dataset, "metric": "cf", "comparison": "interaction",
                            "baseline": "sum of the parts' changes", "n": len(ids), "saving_arm": saving(arm, none, ids),
                            "saving_baseline": "", "acc_arm": sum(combined) / len(ids),
                            "acc_baseline": sum(additive) / len(ids), "diff": diff, "ci_lo": lo, "ci_hi": hi,
                            "test": test, "p": p, "p_holm": ""})
    family = [r for r in out if r["comparison"] == "vs_part"]
    for r, q in zip(family, holm([r["p"] for r in family])):
        r["p_holm"] = q
    return out, missing


def markdown(rows, missing):
    lines = ["# Exp 13: vgc_kind_b + drop every optional property on RoTBench (direct pairs)", "",
             f"Rows: {len(rows)}; Holm over the {sum(r['comparison'] == 'vs_part' for r in rows)} combination-vs-part rows. "
             "In interaction rows `arm` and `base` are changes from `none` (the combination's, and the parts' summed).", "",
             f"Missing: {', '.join(missing) or 'none'}.", "",
             "| model | dataset | comparison | baseline | save arm | save base | arm | base | diff [95% CI] | p | Holm |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        holm_text = f"{r['p_holm']:.3g}" if r["p_holm"] != "" else "—"
        base_saving = f"{r['saving_baseline']:.3f}" if r["saving_baseline"] != "" else "—"
        sign = "+" if r["comparison"] == "interaction" else ""
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['comparison']} | {r['baseline']} | "
                     f"{r['saving_arm']:.3f} | {base_saving} | {r['acc_arm']:{sign}.3f} | {r['acc_baseline']:{sign}.3f} | "
                     f"{r['diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] | {r['p']:.3g} | {holm_text} |")
    return "\n".join(lines) + "\n"


def main():
    rows, missing = exp13(RUNS)
    write(rows, FIELDS, RUNS / "analysis/exp13_dropopt_stack.csv")
    (RUNS / "analysis/exp13_dropopt_stack.md").write_text(markdown(rows, missing), encoding="utf-8")
    print(f"Exp 13: {len(rows)} rows; missing {missing or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
