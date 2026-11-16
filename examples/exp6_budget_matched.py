"""Exp 6 (AnalysisVGC 10.3): budget-matched VGC against the baselines at the same saving, direct paired tests.

`vgcs_text@s` and `vgcs_kind_b@s` delete atoms in score order (text-only VGC's pool, or kind-aware VGC's) until the
schema saving reaches s (examples/build_next_round.py; targets RoTBench 11/22/33%, MetaTool 14/29%, BFCL 7/13%, the
savings the baselines reach). Each arm is paired by task with every baseline whose saving is within TOL of the arm's
(the one-shot text baselines first/last/LLMLingua-2/Selective-Context at r = 0.75/0.5/0.25, EASYTOOL, no_desc), and
with `none`. No interpolation. McNemar on the dataset's main metric (MetaTool selection, BFCL arguments, RoTBench
content filling); bootstrap 95% interval of the difference. Holm over all arm-vs-baseline rows of Exp 6 (one family; the
arm-vs-none rows are reported but not in it).

    python3 examples/exp6_budget_matched.py  ->  runs/analysis/exp6_budget_matched.csv, exp6_budget_matched.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MAIN, RUNS, compare, holm, load_rows, outcome, saving, write

TOL = 0.015
ARMS = ("vgcs_text", "vgcs_kind_b")
BASELINES = tuple(f"{m}@{r}" for m in ("first", "last", "llmlingua2", "selective_context")
                  for r in ("0.75", "0.5", "0.25")) + ("easytool", "no_desc")
FIELDS = ["model", "dataset", "metric", "arm", "baseline", "n", "saving_arm", "saving_baseline", "acc_arm",
          "acc_baseline", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm"]


def exp6(runs):
    out = []
    for folder in sorted(p for p in (runs / "baselines").iterdir() if p.is_dir()):
        model = folder.name
        for dataset, metric in MAIN.items():
            none = load_rows(runs, model, dataset, "none")
            if none is None:
                continue
            arms = sorted(p.stem for p in (folder / dataset).glob("vgcs_*.jsonl") if p.stem.rpartition("@")[0] in ARMS)
            base = {b: rows for b in BASELINES if (rows := load_rows(runs, model, dataset, b)) is not None}
            for arm_name in arms:
                arm = load_rows(runs, model, dataset, arm_name)
                for ref_name, ref in [("none", none), *base.items()]:
                    ids = sorted(set(arm) & set(ref) & set(none))
                    s_arm, s_ref = saving(arm, none, ids), saving(ref, none, ids)
                    if ref_name != "none" and abs(s_arm - s_ref) > TOL:
                        continue
                    a, b = outcome(arm, metric, ids), outcome(ref, metric, ids)
                    diff, lo, hi, test, p = compare(a, b, True)
                    out.append({"model": model, "dataset": dataset, "metric": metric, "arm": arm_name,
                                "baseline": ref_name, "n": len(ids), "saving_arm": s_arm, "saving_baseline": s_ref,
                                "acc_arm": sum(a) / len(a), "acc_baseline": sum(b) / len(b), "diff": diff,
                                "ci_lo": lo, "ci_hi": hi, "test": test, "p": p, "p_holm": ""})
    family = [r for r in out if r["baseline"] != "none"]
    for r, q in zip(family, holm([r["p"] for r in family])):
        r["p_holm"] = q
    return out


def markdown(rows):
    lines = ["# Exp 6: budget-matched VGC vs baselines at the same saving (direct, not interpolated)", "",
             f"Rows: {len(rows)}; Holm over the {sum(r['baseline'] != 'none' for r in rows)} arm-vs-baseline rows.", "",
             "| model | dataset | arm | baseline | save arm | save base | acc arm | acc base | diff [95% CI] | p | Holm |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        holm_text = f"{r['p_holm']:.3g}" if r["p_holm"] != "" else "—"
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['arm']} | {r['baseline']} | "
                     f"{r['saving_arm']:.3f} | {r['saving_baseline']:.3f} | {r['acc_arm']:.3f} | {r['acc_baseline']:.3f} | "
                     f"{r['diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] | {r['p']:.3g} | {holm_text} |")
    return "\n".join(lines) + "\n"


def main():
    rows = exp6(RUNS)
    write(rows, FIELDS, RUNS / "analysis/exp6_budget_matched.csv")
    (RUNS / "analysis/exp6_budget_matched.md").write_text(markdown(rows), encoding="utf-8")
    print(f"Exp 6: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
