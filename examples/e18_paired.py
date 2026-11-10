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

E13 (runs/baselines/e13_matched.csv, MetaTool): each vgc_contrast@τ against the model's own vgc curve at
vgc_contrast's saving, interpolated exactly as E20; Holm's correction over these rows (2 models x 3 τ) as one family.

E21 (runs/baselines/e21_matched.csv, the clean datasets): whether a larger model loses more than the small model of its
family (Qwen 7B for Qwen 14B/32B, Llama 8B for Llama 70B) at the same saving. Per task, the larger model's drop
(<method>@τ - none) minus the small model's drop on its own <method> curve interpolated at the larger model's saving
(the family shares a tokenizer, so savings are comparable). Sign-flip p, no Holm. The same rows for vgc_keepstruct@τ
(VGC with enums and defaults kept) against the small model's vgc curve (comparison cross_model), and keepstruct against
the model's own vgc curve at keepstruct's saving (comparison own_curve, ref_model = model, every model with keepstruct
runs; its drop difference is keepstruct minus the interpolated own vgc accuracy).

Every matched row says `interpolated` = 1 when its reference accuracy is interpolated between two run conditions
(0 < weight < 1) rather than read off one; matched numbers quoted anywhere should carry that label.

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
              "ci_hi", "test", "p", "interpolated"]
E13_FIELDS = ["model", "dataset", "metric", "arm", "own_method", "saving_arm", "acc_arm", "own_lower", "saving_lower",
              "acc_lower", "own_upper", "saving_upper", "acc_upper", "weight", "acc_own_interp", "n", "diff", "ci_lo",
              "ci_hi", "test", "p", "p_holm", "interpolated"]
E21_FIELDS = ["model", "ref_model", "dataset", "metric", "arm", "saving_arm", "acc_none", "acc_arm", "drop", "ref_lower",
              "saving_lower", "ref_upper", "saving_upper", "weight", "ref_acc_none", "ref_drop_interp", "n", "diff",
              "ci_lo", "ci_hi", "test", "p", "interpolated", "comparison", "ref_method"]
E21_REFS = {"qwen2.5_14b-instruct-q8_0": "qwen2.5_7b-instruct-q8_0", "qwen2.5_32b-instruct-q8_0": "qwen2.5_7b-instruct-q8_0",
            "llama3.3_70b-instruct-q4_K_M": "llama3.1_8b-instruct-q8_0"}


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


def e18(runs, missing, models=MODELS):
    out = []
    for model in models:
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


def own_curve(runs, model, dataset, method):
    """{condition: rows} of a model's <method>@τ runs on a dataset (every τ that was run)."""
    folder = runs / "baselines" / model / dataset
    return {p.stem: load_rows(runs, model, dataset, p.stem) for p in folder.glob(f"{method}@*.jsonl")
            if parse_condition(p.stem)[0] == method}


def bracket(save, curve_keys, target):
    """(lower key, upper key, weight) of the curve points around `target` by saving, or None outside the curve."""
    curve = sorted((save[k], k) for k in curve_keys)
    found = [(lo, hi) for lo, hi in zip(curve, curve[1:]) if lo[0] <= target <= hi[0]]
    if not found:
        return None
    (s0, k0), (s1, k1) = found[0]
    return k0, k1, 0.0 if s1 == s0 else (target - s0) / (s1 - s0)


def matched(runs, model, dataset, metric, arm_name, arm, own_method, missing):
    """An arm against the model's own <own_method> curve (none, then every τ) interpolated at the arm's saving."""
    none = load_rows(runs, model, dataset, "none")
    own = own_curve(runs, model, dataset, own_method)
    if none is None or not own:
        missing.append(f"{model} {dataset} {arm_name}: own {own_method} curve or none")
        return None
    arms = {"none": none, arm_name: arm, **own}
    ids = sorted(set(none).intersection(*arms.values()))
    save = {k: saving(v, none, ids) for k, v in arms.items()}
    target = save[arm_name]
    found = bracket(save, [k for k in arms if k != arm_name], target)  # none is the curve's saving-0 end
    if found is None:
        missing.append(f"{model} {dataset} {arm_name}: saving {target:.4f} outside the own curve")
        return None
    k0, k1, w = found
    a0, a1, ax = (outcome(arms[k], metric, ids) for k in (k0, k1, arm_name))
    interp = [(1 - w) * x + w * y for x, y in zip(a0, a1)]
    diff, lo, hi, test, p = compare(ax, interp, binary=w in (0.0, 1.0))
    return {"model": model, "dataset": dataset, "metric": metric, "own_method": own_method, "saving_arm": target,
            "acc_arm": sum(ax) / len(ids), "own_lower": k0, "saving_lower": save[k0], "acc_lower": sum(a0) / len(ids),
            "own_upper": k1, "saving_upper": save[k1], "acc_upper": sum(a1) / len(ids), "weight": w,
            "acc_own_interp": sum(interp) / len(ids), "n": len(ids), "diff": diff, "ci_lo": lo, "ci_hi": hi,
            "test": test, "p": p, "interpolated": int(0 < w < 1)}


def e13(runs, missing):
    out = []
    for model in MODELS:
        for path in sorted((runs / "baselines" / model / "metatool").glob("vgc_contrast@*.jsonl")):
            row = matched(runs, model, "metatool", MAIN["metatool"], path.stem,
                          load_rows(runs, model, "metatool", path.stem), "vgc", missing)
            if row:
                out.append({"arm": path.stem, **row, "p_holm": ""})
    for r, adjusted in zip(out, holm([r["p"] for r in out])):
        r["p_holm"] = adjusted
    return out


def e21(runs, missing):
    """Cross-model rows (vgc, vgc_text, vgc_keepstruct against the small model), then keepstruct against its own vgc."""
    out = []
    for model, ref in E21_REFS.items():
        for arm_method, ref_method in (("vgc", "vgc"), ("vgc_text", "vgc_text"), ("vgc_keepstruct", "vgc")):
            out += e21_rows(runs, model, ref, arm_method, ref_method, "cross_model", missing)
    for model in MODELS + tuple(E21_REFS):
        out += e21_rows(runs, model, model, "vgc_keepstruct", "vgc", "own_curve", missing)
    return out


def e21_rows(runs, model, ref, arm_method, ref_method, comparison, missing):
    """Per dataset and <arm_method>@τ of `model`: its drop minus `ref`'s <ref_method> drop interpolated at its saving."""
    out = []
    for dataset, metric in MAIN.items():
        folder = runs / "baselines" / model / dataset
        none, ref_none = load_rows(runs, model, dataset, "none"), load_rows(runs, ref, dataset, "none")
        if not folder.is_dir() or none is None or ref_none is None:
            continue
        ref_curve = own_curve(runs, ref, dataset, ref_method)
        for condition, arm in sorted(own_curve(runs, model, dataset, arm_method).items()):
            if not ref_curve:
                missing.append(f"{model} {dataset} {condition}: no {ref} {ref_method} curve")
                continue
            ids = sorted(set(none).intersection(arm, ref_none, *ref_curve.values()))
            target = saving(arm, none, ids)
            ref_save = {"none": 0.0, **{k: saving(v, ref_none, ids) for k, v in ref_curve.items()}}
            found = bracket(ref_save, list(ref_save), target)
            if found is None:
                missing.append(f"{model} {dataset} {condition}: saving {target:.4f} outside {ref}'s {ref_method} curve")
                continue
            k0, k1, w = found
            ref_arms = {"none": ref_none, **ref_curve}
            x_none, x_arm, r_none = (outcome(v, metric, ids) for v in (none, arm, ref_none))
            r0, r1 = (outcome(ref_arms[k], metric, ids) for k in (k0, k1))
            drop = [a - b for a, b in zip(x_arm, x_none)]
            ref_drop = [(1 - w) * a + w * b - c for a, b, c in zip(r0, r1, r_none)]
            diffs = [a - b for a, b in zip(drop, ref_drop)]
            lo, hi = stats.paired_delta_ci(drop, ref_drop, samples=SAMPLES, seed=SEED)
            n = len(ids)
            out.append({"model": model, "ref_model": ref, "dataset": dataset, "metric": metric,
                        "arm": condition, "saving_arm": target, "acc_none": sum(x_none) / n,
                        "acc_arm": sum(x_arm) / n, "drop": sum(drop) / n, "ref_lower": k0,
                        "saving_lower": ref_save[k0], "ref_upper": k1, "saving_upper": ref_save[k1],
                        "weight": w, "ref_acc_none": sum(r_none) / n, "ref_drop_interp": sum(ref_drop) / n,
                        "n": n, "diff": sum(diffs) / n, "ci_lo": lo, "ci_hi": hi, "test": "sign_flip",
                        "p": sign_flip_p(diffs), "interpolated": int(0 < w < 1), "comparison": comparison,
                        "ref_method": ref_method})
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
                            "ci_hi": hi, "test": test, "p": p, "interpolated": int(0 < w < 1)})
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
    rows13, rows21 = e13(args.runs, missing), e21(args.runs, missing)
    write(rows18, E18_FIELDS, args.runs / "baselines/e18_paired.csv")
    write(rows20, E20_FIELDS, args.runs / "baselines/e20_matched.csv")
    write(rows13, E13_FIELDS, args.runs / "baselines/e13_matched.csv")
    write(rows21, E21_FIELDS, args.runs / "baselines/e21_matched.csv")
    print(f"E18: {len(rows18)} rows; E20: {len(rows20)} rows; E13: {len(rows13)} rows; E21: {len(rows21)} rows "
          "(E20/E13/E21 references interpolated where interpolated=1)")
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
