"""Exp 15 (AnalysisVGC 10.3, H3): VGC with clean-name scores against VGC with noisy-name scores, on noisy RoTBench.

`vgc_cn@τ` deletes atoms of the noisy schema by scores taken with the Clean tool and parameter names shown to the
rebuilder (examples/score_clean_names.py); `vgc@τ` uses the scores taken on the noisy names. Both are evaluated on the
noisy schema. Per model and τ in {0.8, 0.5}, on the tasks all three conditions (none, vgc, vgc_cn) ran: saving and
accuracy (`cf`, with `ts` and `pi` as supporting metrics) of both arms, the paired difference
vgc_cn - vgc (bootstrap interval, McNemar), and each arm against the full schema. Direct pairs at the same τ, not
matched on saving: the two arms' savings differ and both are reported. Holm over the 10 cf rows of vgc_cn against vgc
(one family).

    python3 examples/exp15_clean_names.py  ->  runs/analysis/exp15_clean_names.csv, exp15_clean_names.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import RUNS, compare, holm, load_rows, outcome, saving, write
from vgc import stats

MODELS = ("qwen2.5_7b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0", "qwen2.5_32b-instruct-q8_0",
          "llama3.1_8b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
TAUS = ("0.8", "0.5")
DATASET, MAIN, METRICS = "rotbench_noisy", "cf", ("cf", "ts", "pi")
FIELDS = ["model", "dataset", "metric", "tau", "n", "saving_vgc_cn", "saving_vgc", "acc_none", "acc_vgc_cn", "acc_vgc",
          "diff", "ci_lo", "ci_hi", "test", "p", "p_holm", "cn_minus_none", "p_cn_vs_none", "vgc_minus_none",
          "p_vgc_vs_none"]


def exp15(runs):
    out, missing = [], []
    for model in MODELS:
        none = load_rows(runs, model, DATASET, "none")
        for tau in TAUS:
            cn, vgc = (load_rows(runs, model, DATASET, f"{c}@{tau}") for c in ("vgc_cn", "vgc"))
            if None in (none, cn, vgc):
                missing.append(f"{model} τ={tau}")
                continue
            ids = sorted(set(none) & set(cn) & set(vgc))
            for metric in METRICS:
                a, b, base = (outcome(rows, metric, ids) for rows in (cn, vgc, none))
                diff, lo, hi, test, p = compare(a, b, binary=True)
                d_cn, _, _, _, p_cn = compare(a, base, binary=True)
                d_vgc, _, _, _, p_vgc = compare(b, base, binary=True)
                out.append({"model": model, "dataset": DATASET, "metric": metric, "tau": tau, "n": len(ids),
                            "saving_vgc_cn": saving(cn, none, ids), "saving_vgc": saving(vgc, none, ids),
                            "acc_none": sum(base) / len(ids), "acc_vgc_cn": sum(a) / len(ids),
                            "acc_vgc": sum(b) / len(ids), "diff": diff, "ci_lo": lo, "ci_hi": hi, "test": test, "p": p,
                            "p_holm": "", "cn_minus_none": d_cn, "p_cn_vs_none": p_cn, "vgc_minus_none": d_vgc,
                            "p_vgc_vs_none": p_vgc})
    family = [r for r in out if r["metric"] == MAIN]
    for r, q in zip(family, holm([r["p"] for r in family])):
        r["p_holm"] = q
    return out, missing


def main(argv=None):
    rows, missing = exp15(RUNS)
    out = RUNS / "analysis"
    write(rows, FIELDS, out / "exp15_clean_names.csv")
    main_rows = [r for r in rows if r["metric"] == MAIN]
    keys = ["model", "tau", "n", "saving_vgc_cn", "saving_vgc", "acc_none", "acc_vgc_cn", "acc_vgc", "diff", "ci_lo",
            "ci_hi", "p", "p_holm"]
    text = ["# Exp 15 (H3): clean-name scores against noisy-name scores, noisy RoTBench", "",
            "`vgc_cn@τ` against `vgc@τ`, both evaluated on the noisy schema; `diff` = vgc_cn - vgc on `cf` (paired "
            "bootstrap interval, McNemar, Holm over these rows). Direct pairs at the same τ; the savings differ. "
            "All metrics and each arm against the full schema: exp15_clean_names.csv.", "",
            stats.to_markdown([{k: r[k] for k in keys} for r in main_rows]), ""]
    if missing:
        text += ["Missing: " + "; ".join(missing), ""]
    (out / "exp15_clean_names.md").write_text("\n".join(text), encoding="utf-8")
    print(f"Wrote {out / 'exp15_clean_names.csv'} and .md; missing: {missing or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
