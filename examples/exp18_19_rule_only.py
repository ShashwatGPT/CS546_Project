"""Exp 18-19 (AnalysisVGC 10.3): VGC-CEE (rule-only) conditions against kind-aware VGC.

The four conditions of examples/build_rule_only.py (vgc_kind_b_slimopt and _rmopt: Exp 18; vgc_kind_b_fmt and _short:
Exp 19), per model and dataset (BFCL arguments, RoTBench and noisy RoTBench cf; slimopt on BFCL only, since on
RoTBench it equals Exp 13's vgc_kind_b_dropopt), each as a direct pair on the same tasks against

    vgc_kind_b           the base it edits (the Holm family, with the pairs against none in a family of their own)
    vgc_kind_b_dropopt   Exp 13's optional-property deletion
    none                 the vanilla prompt

with the main metric of both arms, the paired diff, bootstrap interval, p (McNemar when both arms are 0/1, sign flips
otherwise) and each arm's schema saving against none. The arms sit at different savings; nothing is interpolated.
Standard library only.

    python3 examples/exp18_19_rule_only.py  ->  runs/analysis/exp18_19_rule_only.csv, exp18_19_rule_only.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import E21_REFS, MAIN, MODELS, RUNS, compare, holm, load_rows, outcome, saving, write
from vgc import stats

CONDITIONS = {"vgc_kind_b_slimopt": ("bfcl",), "vgc_kind_b_rmopt": ("bfcl", "rotbench", "rotbench_noisy"),
              "vgc_kind_b_fmt": ("bfcl", "rotbench", "rotbench_noisy"),
              "vgc_kind_b_short": ("bfcl", "rotbench", "rotbench_noisy")}
REFS = ("vgc_kind_b", "vgc_kind_b_dropopt", "none")
FIELDS = ["model", "dataset", "metric", "condition", "ref", "n", "acc", "acc_ref", "diff", "ci_lo", "ci_hi", "test",
          "p", "p_holm", "saving", "saving_ref"]


def mean(xs):
    return sum(xs) / len(xs)


def analyse(runs, missing, models):
    out = []
    for model in models:
        for condition, datasets in CONDITIONS.items():
            for dataset in datasets:
                metric = MAIN[dataset]
                arm, none = load_rows(runs, model, dataset, condition), load_rows(runs, model, dataset, "none")
                if arm is None or none is None:
                    missing.append(f"{model} {dataset} {condition}")
                    continue
                for name in REFS:
                    ref = none if name == "none" else load_rows(runs, model, dataset, name)
                    if ref is None:
                        missing.append(f"{model} {dataset} {condition}: no {name} rows")
                        continue
                    ids = sorted(set(arm) & set(ref) & set(none))
                    a, b = outcome(arm, metric, ids), outcome(ref, metric, ids)
                    diff, lo, hi, test, p = compare(a, b, binary=all(v in (0, 1) for v in a + b))
                    out.append({"model": model, "dataset": dataset, "metric": metric, "condition": condition,
                                "ref": name, "n": len(ids), "acc": mean(a), "acc_ref": mean(b), "diff": diff,
                                "ci_lo": lo, "ci_hi": hi, "test": test, "p": p, "saving": saving(arm, none, ids),
                                "saving_ref": saving(ref, none, ids)})
    for name in ("vgc_kind_b", "none"):
        family = [r for r in out if r["ref"] == name]
        for r, q in zip(family, holm([r["p"] for r in family])):
            r["p_holm"] = q
    return out


def main(argv=None):
    missing = []
    rows = analyse(RUNS, missing, MODELS + tuple(E21_REFS))
    out = RUNS / "analysis"
    out.mkdir(exist_ok=True)
    write(rows, FIELDS, out / "exp18_19_rule_only.csv")
    text = ["# Exp 18-19: VGC-CEE (rule-only) against kind-aware VGC", "",
            "Direct pairs at each arm's own saving (not matched, nothing interpolated). Holm over all pairs against "
            "vgc_kind_b, and separately over all pairs against none. All rows: exp18_19_rule_only.csv.", ""]
    for condition in CONDITIONS:
        base = [r for r in rows if r["condition"] == condition and r["ref"] == "vgc_kind_b"]
        if not base:
            continue
        worse = sum(r["p_holm"] < 0.05 and r["diff"] < 0 for r in base)
        better = sum(r["p_holm"] < 0.05 and r["diff"] > 0 for r in base)
        line = (f"{condition} vs vgc_kind_b: {len(base)} cells, {worse} significantly worse, {better} significantly "
                f"better; diff {min(r['diff'] for r in base):+.3f} to {max(r['diff'] for r in base):+.3f}, mean "
                f"{mean([r['diff'] for r in base]):+.4f}; saving {mean([r['saving'] for r in base]):.1%} vs "
                f"{mean([r['saving_ref'] for r in base]):.1%}")
        print(line)
        text += [f"## {condition}", "", line + ".", ""]
        for name in REFS:
            rs = [{k: r.get(k, "") for k in ("model", "dataset", "acc", "acc_ref", "diff", "ci_lo", "ci_hi", "p",
                                             "p_holm", "saving", "saving_ref")}
                  for r in rows if r["condition"] == condition and r["ref"] == name]
            if rs:
                text += [f"### against {name}", "", stats.to_markdown(rs), ""]
    if missing:
        text += ["## Missing", ""] + [f"- {m}" for m in missing] + [""]
    (out / "exp18_19_rule_only.md").write_text("\n".join(text), encoding="utf-8")
    print(f"{len(rows)} rows, {len(missing)} missing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
