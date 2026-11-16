"""Exp 8-11 (AnalysisVGC 10.3): the new points of the baseline curves and the kind ablations at scale, direct pairs.

    Exp 8   light text baselines in VGC's saving range: last@0.9, llmlingua2@0.9, selective_context@0.9
    Exp 9   the EASYTOOL curve: the cached rewrite followed by last-k at 0.75 and 0.5
    Exp 10  the retrieval curve on MetaTool: BM25 and dense top-k at k = 3, 20, 40 (k = 5, 10 from E22 for the curve)
    Exp 11  kind ablations on the large models: drop_<kind> on RoTBench clean and noisy (Qwen 14B/32B, Llama 70B) and
            on BFCL (Llama 70B)

Every condition is paired by task with `none` on the dataset's main metric (McNemar, bootstrap 95% interval) and, for
Exp 8 and 9, with `vgc_kind_b`, the VGC setting we report (`diff_vs_kind_b` is the condition minus vgc_kind_b; the two
savings differ and both are in the row, so this is not a matched-savings comparison). No interpolation. Holm per
experiment: over its condition-vs-none rows, and separately over its condition-vs-vgc_kind_b rows (Exp 8, 9). Rows
marked `earlier` = 1 come from an earlier experiment and are shown for the curve only; they are in no Holm family.
A cell whose file is missing is listed and skipped, so the script can run before an experiment is complete.

    python3 examples/exp8_11_points.py  ->  runs/analysis/exp8_light_baselines, exp9_easytool_curve,
                                            exp10_retrieval_curve, exp11_kind_ablations (.csv and .md)
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MAIN, RUNS, compare, holm, load_rows, outcome, saving, write

ALL = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
       "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
LARGE = ALL[2:]
KINDS = ("drop_description", "drop_param_description", "drop_optional_property", "drop_enum", "drop_default")
EXPERIMENTS = {  # name: (file stem, title, [(models, datasets, conditions, earlier)], reference arm or None)
    "Exp 8": ("exp8_light_baselines", "light text baselines at r = 0.9",
              [(ALL, tuple(MAIN), ("last@0.9", "llmlingua2@0.9", "selective_context@0.9"), 0)], "vgc_kind_b"),
    "Exp 9": ("exp9_easytool_curve", "EASYTOOL rewrite, then last-k",
              [(ALL, tuple(MAIN), ("easytool",), 1),
               (ALL, tuple(MAIN), ("easytool_last@0.75", "easytool_last@0.5"), 0)], "vgc_kind_b"),
    "Exp 10": ("exp10_retrieval_curve", "retrieval top-k on MetaTool",
               [(ALL, ("metatool",), tuple(f"{r}{k}" for r in ("bm25top", "dense") for k in (5, 10)), 1),
                (ALL, ("metatool",), tuple(f"{r}{k}" for r in ("bm25top", "dense") for k in (3, 20, 40)), 0)], None),
    "Exp 11": ("exp11_kind_ablations", "kind ablations on the large models",
               [(LARGE, ("rotbench", "rotbench_noisy"), KINDS[:3], 0), (LARGE[2:], ("bfcl",), KINDS, 0)], None),
}
FIELDS = ["model", "dataset", "metric", "condition", "earlier", "n", "saving", "acc", "acc_none", "diff", "ci_lo",
          "ci_hi", "test", "p", "p_holm", "saving_kind_b", "acc_kind_b", "diff_vs_kind_b", "p_vs_kind_b",
          "p_holm_vs_kind_b"]


def points(runs, blocks, reference):
    out, missing = [], []
    for models, datasets, conditions, earlier in blocks:
        for model in models:
            for dataset in datasets:
                metric = MAIN[dataset]
                none = load_rows(runs, model, dataset, "none")
                ref = load_rows(runs, model, dataset, reference) if reference else None
                for condition in conditions:
                    arm = load_rows(runs, model, dataset, condition)
                    if arm is None or none is None:
                        missing.append(f"{model.split('-')[0]} {dataset} {condition}")
                        continue
                    ids = sorted(set(arm) & set(none) & (set(ref) if ref else set(arm)))
                    a, b = outcome(arm, metric, ids), outcome(none, metric, ids)
                    diff, lo, hi, test, p = compare(a, b, True)
                    row = {"model": model, "dataset": dataset, "metric": metric, "condition": condition,
                           "earlier": earlier, "n": len(ids), "saving": saving(arm, none, ids),
                           "acc": sum(a) / len(a), "acc_none": sum(b) / len(b), "diff": diff, "ci_lo": lo, "ci_hi": hi,
                           "test": test, "p": p, "p_holm": "", "saving_kind_b": "", "acc_kind_b": "",
                           "diff_vs_kind_b": "", "p_vs_kind_b": "", "p_holm_vs_kind_b": ""}
                    if ref:
                        r = outcome(ref, metric, ids)
                        diff_r, _, _, _, p_r = compare(a, r, True)
                        row.update(saving_kind_b=saving(ref, none, ids), acc_kind_b=sum(r) / len(r),
                                   diff_vs_kind_b=diff_r, p_vs_kind_b=p_r)
                    out.append(row)
    new = [r for r in out if not r["earlier"]]
    for r, q in zip(new, holm([r["p"] for r in new])):
        r["p_holm"] = q
    versus = [r for r in new if r["p_vs_kind_b"] != ""]
    for r, q in zip(versus, holm([r["p_vs_kind_b"] for r in versus])):
        r["p_holm_vs_kind_b"] = q
    return out, missing


def markdown(name, title, rows, missing, reference):
    new = sum(not r["earlier"] for r in rows)
    lines = [f"# {name}: {title} (direct pairs with `none`, not interpolated)", "",
             f"Rows: {len(rows)}; Holm over the {new} new condition-vs-none rows"
             + (f", and separately over the {new} condition-vs-{reference} rows" if reference else "")
             + ". Rows marked * are from an earlier experiment (curve only, no Holm).", "",
             f"Missing: {', '.join(missing) or 'none'}.", "",
             "| model | dataset | condition | saving | acc | none | diff [95% CI] | p | Holm |"
             + (" kind_b saving | kind_b acc | vs kind_b | p | Holm |" if reference else ""),
             "|---|---|---|---|---|---|---|---|---|" + ("---|---|---|---|---|" if reference else "")]
    for r in rows:
        number = lambda v, f: format(v, f) if v != "" else "—"  # noqa: E731
        line = (f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['condition']}{'*' if r['earlier'] else ''} | "
                f"{r['saving']:.3f} | {r['acc']:.3f} | {r['acc_none']:.3f} | {r['diff']:+.3f} [{r['ci_lo']:+.3f}, "
                f"{r['ci_hi']:+.3f}] | {r['p']:.3g} | {number(r['p_holm'], '.3g')} |")
        if reference:
            line += (f" {number(r['saving_kind_b'], '.3f')} | {number(r['acc_kind_b'], '.3f')} | "
                     f"{number(r['diff_vs_kind_b'], '+.3f')} | {number(r['p_vs_kind_b'], '.3g')} | "
                     f"{number(r['p_holm_vs_kind_b'], '.3g')} |")
        lines.append(line)
    return "\n".join(lines) + "\n"


def main():
    for name, (stem, title, blocks, reference) in EXPERIMENTS.items():
        rows, missing = points(RUNS, blocks, reference)
        write(rows, FIELDS, RUNS / f"analysis/{stem}.csv")
        (RUNS / f"analysis/{stem}.md").write_text(markdown(name, title, rows, missing, reference), encoding="utf-8")
        print(f"{name}: {len(rows)} rows; missing {len(missing)}: {', '.join(missing[:8])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
