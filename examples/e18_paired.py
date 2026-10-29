"""E18 and E20 (TODOs.md 3b): paired tests of VGC against its controls at matched schema savings.

E18 (runs/baselines/e18_paired.csv): per model, dataset (metatool, bfcl, rotbench, rotbench_noisy, each on its main
metric) and τ in {0.95, 0.8, 0.5}, three comparisons: vgc vs random, vgc vs inverse, random vs inverse. The random arm
appears once per seed (exact McNemar, paired bootstrap interval) and pooled: each task's outcome averaged over the 3
seeds, a paired bootstrap interval of the per-task differences and a sign-flip permutation p-value. vgc vs inverse is
one pair of 0/1 outcomes (McNemar). Holm's correction is applied within two families: the pooled vgc-vs-random rows and
the vgc-vs-inverse rows (2 models x 4 datasets x 3 τ each); the per-seed and random-vs-inverse rows are supporting and
get no p_holm. `saving_flag` marks a cell where an arm's schema saving differs from vgc@τ's by more than 0.1 pp.

E20 (runs/baselines/e20_matched.csv): each xfer_<method>@τ against the model's own <method> curve at xfer's saving. The
own curve runs through none (saving 0) and every own <method>@τ that was run, by saving; it is interpolated linearly
between the two points that bracket xfer's saving, with the same weight for every task, so the per-task difference is
xfer - ((1 - w) * lower + w * upper), bootstrapped and sign-flip tested like the pooled E18 rows. The bracketing points
and their accuracies are in the row. Savings are against `none` over the paired tasks, as in summary.csv.

Tasks are paired by id over the tasks every arm of a row has. Cells with a missing file are skipped and listed.
Standard library only.

    python3 examples/e18_paired.py
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import stats
from vgc.baselines import parse_condition

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0")
TAUS = (0.95, 0.8, 0.5)
SEEDS = (0, 1, 2)
SAMPLES = 10000
SEED = 0
TOLERANCE = 0.001  # 0.1 pp of schema saving
E18_FIELDS = ["model", "dataset", "metric", "tau", "comparison", "arm_a", "arm_b", "saving_a", "saving_b",
              "saving_vgc", "acc_a", "acc_b", "n", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm", "saving_flag"]
E20_FIELDS = ["model", "dataset", "metric", "xfer", "own_method", "saving_xfer", "acc_xfer", "own_lower", "saving_lower",
              "acc_lower", "own_upper", "saving_upper", "acc_upper", "weight", "acc_own_interp", "n", "diff", "ci_lo",
              "ci_hi", "test", "p"]


def holm(pvalues):
    """Holm-Bonferroni adjusted p-values, in the input order."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    out, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        out[i] = running
    return out


def sign_flip_p(diffs, samples=SAMPLES, seed=SEED):
    """Two-sided paired permutation p-value for mean(diffs) = 0: each difference's sign flipped at random.

    Zero differences never change the statistic, so only the others are flipped. (count + 1) / (samples + 1).
    """
    nonzero = [d for d in diffs if d]
    if not nonzero:
        return 1.0
    observed = abs(sum(nonzero)) - 1e-12
    rng = random.Random(seed)
    hits = sum(abs(sum(d if rng.random() < 0.5 else -d for d in nonzero)) >= observed for _ in range(samples))
    return (hits + 1) / (samples + 1)


def load_rows(runs, model, dataset, condition):
    path = runs / "baselines" / model / dataset / f"{condition}.jsonl"
    if not path.exists():
        return None
    return {r["id"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}


def saving(rows, none, ids):
    return 1 - sum(rows[i]["schema_tokens"] for i in ids) / sum(none[i]["schema_tokens"] for i in ids)


def outcome(rows, metric, ids):
    return [float(bool(rows[i][metric])) for i in ids]


def compare(a, b, binary):
    """diff, CI and p of mean(a) - mean(b), paired: McNemar when both arms are 0/1, else sign flips."""
    diffs = [x - y for x, y in zip(a, b)]
    lo, hi = stats.paired_delta_ci(a, b, samples=SAMPLES, seed=SEED)
    if binary:
        gained = sum(1 for x, y in zip(a, b) if x > y)
        lost = sum(1 for x, y in zip(a, b) if x < y)
        test, p = "mcnemar", stats.mcnemar(gained, lost)
    else:
        test, p = "sign_flip", sign_flip_p(diffs)
    return sum(diffs) / len(diffs), lo, hi, test, p


def e18(runs, missing):
    out = []
    for model in MODELS:
        for dataset, metric in MAIN.items():
            none = load_rows(runs, model, dataset, "none")
            for tau in TAUS:
                arms = {"vgc": load_rows(runs, model, dataset, f"vgc@{tau:g}"),
                        "inverse": load_rows(runs, model, dataset, f"inverse@{tau:g}")}
                arms.update({f"random_s{s}": load_rows(runs, model, dataset, f"random@{tau:g}_s{s}") for s in SEEDS})
                absent = [k for k, v in arms.items() if v is None] + (["none"] if none is None else [])
                if absent:
                    missing.append(f"{model} {dataset} τ={tau:g}: {', '.join(absent)}")
                    continue
                ids = sorted(set(none).intersection(*arms.values()))
                acc = {k: outcome(v, metric, ids) for k, v in arms.items()}
                save = {k: saving(v, none, ids) for k, v in arms.items()}
                seeds = [f"random_s{s}" for s in SEEDS]
                acc["random"] = [sum(acc[s][i] for s in seeds) / len(seeds) for i in range(len(ids))]
                save["random"] = sum(save[s] for s in seeds) / len(seeds)
                pairs = [("vgc_vs_random", "vgc", "random")] + [("vgc_vs_random_seed", "vgc", s) for s in seeds]
                pairs += [("vgc_vs_inverse", "vgc", "inverse"), ("random_vs_inverse", "random", "inverse")]
                pairs += [("random_seed_vs_inverse", s, "inverse") for s in seeds]
                for comparison, a, b in pairs:
                    diff, lo, hi, test, p = compare(acc[a], acc[b], binary="random" != a and "random" != b)
                    flag = any(abs(save[k] - save["vgc"]) > TOLERANCE for k in (a, b) if k != "random") or (
                        "random" in (a, b) and any(abs(save[s] - save["vgc"]) > TOLERANCE for s in seeds))
                    out.append({"model": model, "dataset": dataset, "metric": metric, "tau": tau,
                                "comparison": comparison, "arm_a": a, "arm_b": b, "saving_a": save[a],
                                "saving_b": save[b], "saving_vgc": save["vgc"], "acc_a": sum(acc[a]) / len(ids),
                                "acc_b": sum(acc[b]) / len(ids), "n": len(ids), "diff": diff, "ci_lo": lo,
                                "ci_hi": hi, "test": test, "p": p, "p_holm": "", "saving_flag": int(flag)})
    for family in ("vgc_vs_random", "vgc_vs_inverse"):
        rows = [r for r in out if r["comparison"] == family]
        for r, adjusted in zip(rows, holm([r["p"] for r in rows])):
            r["p_holm"] = adjusted
    return out


def e20(runs, missing):
    out = []
    for model in MODELS:
        folder = runs / "baselines" / model
        for dataset, metric in MAIN.items():
            if not (folder / dataset).is_dir():
                continue
            none = load_rows(runs, model, dataset, "none")
            for path in sorted((folder / dataset).glob("xfer_*.jsonl")):
                xfer = path.stem
                own_method = xfer[len("xfer_"):].partition("@")[0]
                own = {p.stem: load_rows(runs, model, dataset, p.stem)
                       for p in (folder / dataset).glob(f"{own_method}@*.jsonl")
                       if parse_condition(p.stem)[0] == own_method}
                if none is None or not own:
                    missing.append(f"{model} {dataset} {xfer}: own {own_method} curve or none")
                    continue
                arms = {"none": none, xfer: load_rows(runs, model, dataset, xfer), **own}
                ids = sorted(set(none).intersection(*arms.values()))
                save = {k: saving(v, none, ids) for k, v in arms.items()}
                curve = sorted((save[k], k) for k in arms if k != xfer)  # none is the curve's saving-0 end
                target = save[xfer]
                bracket = [(lo, hi) for lo, hi in zip(curve, curve[1:]) if lo[0] <= target <= hi[0]]
                if not bracket:
                    missing.append(f"{model} {dataset} {xfer}: saving {target:.4f} outside the own curve")
                    continue
                (s0, k0), (s1, k1) = bracket[0]
                w = 0.0 if s1 == s0 else (target - s0) / (s1 - s0)
                a0, a1, ax = (outcome(arms[k], metric, ids) for k in (k0, k1, xfer))
                interp = [(1 - w) * x + w * y for x, y in zip(a0, a1)]
                diff, lo, hi, test, p = compare(ax, interp, binary=w in (0.0, 1.0))
                out.append({"model": model, "dataset": dataset, "metric": metric, "xfer": xfer,
                            "own_method": own_method, "saving_xfer": target, "acc_xfer": sum(ax) / len(ids),
                            "own_lower": k0, "saving_lower": s0, "acc_lower": sum(a0) / len(ids), "own_upper": k1,
                            "saving_upper": s1, "acc_upper": sum(a1) / len(ids), "weight": w,
                            "acc_own_interp": sum(interp) / len(ids), "n": len(ids), "diff": diff, "ci_lo": lo,
                            "ci_hi": hi, "test": test, "p": p})
    return out


def write(rows, fields, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()})
    tmp.replace(path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    missing = []
    rows18, rows20 = e18(args.runs, missing), e20(args.runs, missing)
    write(rows18, E18_FIELDS, args.runs / "baselines/e18_paired.csv")
    write(rows20, E20_FIELDS, args.runs / "baselines/e20_matched.csv")
    print(f"E18: {len(rows18)} rows; E20: {len(rows20)} rows")
    for line in missing:
        print(f"  skipped {line}")
    for r in rows18:
        if r["comparison"] == "vgc_vs_random":
            print(f"  {r['model'][:5]} {r['dataset']:14} τ={r['tau']:<4g} vgc {r['acc_a']:.3f} random {r['acc_b']:.3f} "
                  f"diff {r['diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p_holm {r['p_holm']:.3g}"
                  f"{' SAVING MISMATCH' if r['saving_flag'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
