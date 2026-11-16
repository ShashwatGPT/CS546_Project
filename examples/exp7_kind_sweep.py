"""Exp 7 (AnalysisVGC 10.3): the kind-aware VGC curve over the tool-description threshold.

Kind-aware VGC never deletes enums, defaults or optional properties; parameter descriptions go at τ = 0.9 and tool
descriptions at τ_d. Five points: τ_d = 0.3 (`vgc_kind_d03`), 0.5 (`vgc_kind_a`), 0.6 (`vgc_kind_d06`), 0.7
(`vgc_kind_d07`), 0.8 (`vgc_kind_b`). Each point is paired by task with `none` on the dataset's main metric (McNemar,
bootstrap 95% interval) and with `vgc_kind_b`, the setting we report (McNemar, unadjusted). Direct pairs, no
interpolation. Holm over all point-vs-none rows of Exp 7 (one family).

    python3 examples/exp7_kind_sweep.py  ->  runs/analysis/exp7_kind_sweep.csv, exp7_kind_sweep.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MAIN, RUNS, compare, holm, load_rows, outcome, saving, write

POINTS = (("0.3", "vgc_kind_d03"), ("0.5", "vgc_kind_a"), ("0.6", "vgc_kind_d06"), ("0.7", "vgc_kind_d07"),
          ("0.8", "vgc_kind_b"))
FIELDS = ["model", "dataset", "metric", "tau_d", "condition", "n", "saving", "acc", "acc_none", "diff", "ci_lo", "ci_hi",
          "test", "p", "p_holm", "diff_vs_kind_b", "p_vs_kind_b"]


def exp7(runs):
    out, missing = [], []
    for folder in sorted(p for p in (runs / "baselines").iterdir() if p.is_dir()):
        model = folder.name
        for dataset, metric in MAIN.items():
            none, ref = load_rows(runs, model, dataset, "none"), load_rows(runs, model, dataset, "vgc_kind_b")
            for tau_d, name in POINTS:
                arm = load_rows(runs, model, dataset, name)
                if none is None or ref is None or arm is None:
                    missing.append(f"{model} {dataset} {name}")
                    continue
                ids = sorted(set(arm) & set(none) & set(ref))
                a, b, r = outcome(arm, metric, ids), outcome(none, metric, ids), outcome(ref, metric, ids)
                diff, lo, hi, test, p = compare(a, b, True)
                diff_b, _, _, _, p_b = compare(a, r, True) if name != "vgc_kind_b" else (0.0, 0, 0, "", "")
                out.append({"model": model, "dataset": dataset, "metric": metric, "tau_d": tau_d, "condition": name,
                            "n": len(ids), "saving": saving(arm, none, ids), "acc": sum(a) / len(a),
                            "acc_none": sum(b) / len(b), "diff": diff, "ci_lo": lo, "ci_hi": hi, "test": test, "p": p,
                            "p_holm": "", "diff_vs_kind_b": diff_b, "p_vs_kind_b": p_b})
    for r, q in zip(out, holm([r["p"] for r in out])):
        r["p_holm"] = q
    return out, missing


def markdown(rows, missing):
    lines = ["# Exp 7: kind-aware VGC over the tool-description threshold (direct pairs with `none`)", "",
             f"Rows: {len(rows)}; Holm over all of them. Missing cells: {', '.join(missing) or 'none'}.", "",
             "| model | dataset | τ_d | saving | acc | none | diff [95% CI] | p | Holm | vs kind_b (p) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        versus = f"{r['diff_vs_kind_b']:+.3f} ({r['p_vs_kind_b']:.3g})" if r["p_vs_kind_b"] != "" else "—"
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['tau_d']} | {r['saving']:.3f} | {r['acc']:.3f} | "
                     f"{r['acc_none']:.3f} | {r['diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] | {r['p']:.3g} | "
                     f"{r['p_holm']:.3g} | {versus} |")
    return "\n".join(lines) + "\n"


def main():
    rows, missing = exp7(RUNS)
    write(rows, FIELDS, RUNS / "analysis/exp7_kind_sweep.csv")
    (RUNS / "analysis/exp7_kind_sweep.md").write_text(markdown(rows, missing), encoding="utf-8")
    print(f"Exp 7: {len(rows)} rows; missing {missing or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
