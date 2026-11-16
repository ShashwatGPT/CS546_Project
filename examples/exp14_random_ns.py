"""Exp 14 (AnalysisVGC 10.3): keepstruct VGC against random deletion of non-structural atoms at the same saving.

`vgc_keepstruct@τ` is VGC that never deletes structure (enums, enum values, defaults, optional properties holding one).
`random_ns@τ_s<k>` deletes random atoms (seed k) from the pool keepstruct may delete, until keepstruct's saving
(examples/build_next_round.py). BFCL arguments, Qwen 14B / 32B and Llama 70B, τ in {0.8, 0.5}: with structure protected
in both arms, does the verifier's choice still beat chance? As E18: the random arm pooled over its 3 seeds (per-task
mean, paired bootstrap interval, sign-flip p) and per seed (McNemar, supporting). Direct pairs, no interpolation. Holm
over the pooled rows (one family). `saving_flag` marks a seed whose saving differs from keepstruct's by over 0.1 pp.

    python3 examples/exp14_random_ns.py  ->  runs/analysis/exp14_random_ns.csv, exp14_random_ns.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import RUNS, SEEDS, TOLERANCE, compare, holm, load_rows, outcome, saving, write

MODELS = ("qwen2.5_14b-instruct-q8_0", "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
TAUS = ("0.8", "0.5")
FIELDS = ["model", "dataset", "metric", "tau", "comparison", "arm_b", "n", "saving_keepstruct", "saving_b",
          "acc_keepstruct", "acc_b", "acc_none", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm", "saving_flag"]


def exp14(runs):
    out, missing = [], []
    for model in MODELS:
        none = load_rows(runs, model, "bfcl", "none")
        for tau in TAUS:
            arms = {"keepstruct": load_rows(runs, model, "bfcl", f"vgc_keepstruct@{tau}")}
            arms.update({f"s{s}": load_rows(runs, model, "bfcl", f"random_ns@{tau}_s{s}") for s in SEEDS})
            absent = [k for k, v in arms.items() if v is None]
            if absent or none is None:
                missing.append(f"{model} τ={tau}: {', '.join(absent) or 'none'}")
                continue
            ids = sorted(set(none).intersection(*arms.values()))
            acc = {k: outcome(v, "arguments", ids) for k, v in arms.items()}
            save = {k: saving(v, none, ids) for k, v in arms.items()}
            seeds = [f"s{s}" for s in SEEDS]
            acc["pooled"] = [sum(acc[s][i] for s in seeds) / len(seeds) for i in range(len(ids))]
            save["pooled"] = sum(save[s] for s in seeds) / len(seeds)
            flag = int(any(abs(save[s] - save["keepstruct"]) > TOLERANCE for s in seeds))
            base = sum(outcome(none, "arguments", ids)) / len(ids)
            for b in ["pooled", *seeds]:
                diff, lo, hi, test, p = compare(acc["keepstruct"], acc[b], binary=b != "pooled")
                out.append({"model": model, "dataset": "bfcl", "metric": "arguments", "tau": tau,
                            "comparison": "keepstruct_vs_random_ns" + ("" if b == "pooled" else "_seed"),
                            "arm_b": "random_ns" if b == "pooled" else f"random_ns_{b}", "n": len(ids),
                            "saving_keepstruct": save["keepstruct"], "saving_b": save[b],
                            "acc_keepstruct": sum(acc["keepstruct"]) / len(ids), "acc_b": sum(acc[b]) / len(ids),
                            "acc_none": base, "diff": diff, "ci_lo": lo, "ci_hi": hi, "test": test, "p": p,
                            "p_holm": "", "saving_flag": flag})
    family = [r for r in out if r["comparison"] == "keepstruct_vs_random_ns"]
    for r, q in zip(family, holm([r["p"] for r in family])):
        r["p_holm"] = q
    return out, missing


def markdown(rows, missing):
    lines = ["# Exp 14: keepstruct VGC vs random deletion of non-structural atoms at the same saving (BFCL, direct)", "",
             f"Rows: {len(rows)}; Holm over the {sum(r['p_holm'] != '' for r in rows)} pooled rows. "
             f"Missing: {', '.join(missing) or 'none'}.", "",
             "| model | τ | arm b | save keepstruct | save b | keepstruct | b | none | diff [95% CI] | p | Holm | flag |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        holm_text = f"{r['p_holm']:.3g}" if r["p_holm"] != "" else "—"
        lines.append(f"| {r['model'].split('-')[0]} | {r['tau']} | {r['arm_b']} | {r['saving_keepstruct']:.3f} | "
                     f"{r['saving_b']:.3f} | {r['acc_keepstruct']:.3f} | {r['acc_b']:.3f} | {r['acc_none']:.3f} | "
                     f"{r['diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] | {r['p']:.3g} | {holm_text} | "
                     f"{r['saving_flag']} |")
    return "\n".join(lines) + "\n"


def main():
    rows, missing = exp14(RUNS)
    write(rows, FIELDS, RUNS / "analysis/exp14_random_ns.csv")
    (RUNS / "analysis/exp14_random_ns.md").write_text(markdown(rows, missing), encoding="utf-8")
    print(f"Exp 14: {len(rows)} rows; missing {missing or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
