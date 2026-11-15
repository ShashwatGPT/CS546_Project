"""Exp 3 (AnalysisVGC 10.3, test C): noisy RoTBench split by noise level.

The level is in each task's id and category (vgc/benchmarks.py: rotbench_<level>_<i>, rotbench_t3_<level>_<i>;
levels slight, medium, heavy, union). origin/noisy-by-level has per-level accuracies against none
(runs/baselines/rotbench_noisy_by_level.csv); this adds the question test C asks, H3: does VGC's choice of atoms get
worse than random as names get noisier?

Per model and level:
    accuracy   content filling (cf) for the main conditions (rows kind=accuracy)
    vgc_vs_random   vgc@τ minus the mean of random@τ_s0..s2 on the same tasks (τ = 0.95, 0.8, 0.5), paired: bootstrap
                    95% interval and a sign-flip test (random's mean is not 0/1). Holm over these rows as one family.
A slope row per model and τ regresses the per-level vgc - random difference on level order (slight 1, medium 2,
heavy 3; union excluded), descriptive only.

    python3 examples/exp3_noisy_by_level.py   ->  runs/analysis/exp3_noisy_by_level.csv, exp3_noisy_by_level.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import RUNS, holm, load_rows, sign_flip_p, write
from vgc import stats

DATASET, METRIC = "rotbench_noisy", "cf"
LEVELS = ("slight", "medium", "heavy", "union")
MAIN = ("none", "vgc@0.95", "vgc@0.8", "vgc@0.5", "vgc_text@0.8", "vgc_kind_b", "first@0.5", "last@0.5",
        "llmlingua2@0.5", "selective_context@0.5", "easytool", "no_desc")
TAUS = ("0.95", "0.8", "0.5")
FIELDS = ["model", "kind", "level", "condition", "tau", "n", "acc", "acc_vgc", "acc_random", "diff", "ci_lo", "ci_hi",
          "p", "p_holm", "slope_per_level"]


def level_of(task_id):
    for level in LEVELS:
        if f"_{level}_" in task_id:
            return level
    raise ValueError(task_id)


def main():
    out = []
    models = sorted(p.name for p in (RUNS / "baselines").iterdir() if (p / DATASET).is_dir())
    for model in models:
        rows = {c: load_rows(RUNS, model, DATASET, c) for c in MAIN}
        for c, data in rows.items():
            if data is None:
                continue
            for level in LEVELS:
                ids = [i for i in data if level_of(i) == level]
                out.append({"model": model, "kind": "accuracy", "level": level, "condition": c, "n": len(ids),
                            "acc": sum(bool(data[i][METRIC]) for i in ids) / len(ids)})
        for tau in TAUS:
            vgc = load_rows(RUNS, model, DATASET, f"vgc@{tau}")
            rnd = [load_rows(RUNS, model, DATASET, f"random@{tau}_s{s}") for s in range(3)]
            if vgc is None or any(r is None for r in rnd):
                continue
            diffs_by_level = {}
            for level in LEVELS:
                ids = sorted(i for i in vgc if level_of(i) == level and all(i in r for r in rnd))
                a = [float(bool(vgc[i][METRIC])) for i in ids]
                b = [sum(bool(r[i][METRIC]) for r in rnd) / 3 for i in ids]
                lo, hi = stats.paired_delta_ci(a, b, samples=10000, seed=0)
                diff = sum(a) / len(a) - sum(b) / len(b)
                diffs_by_level[level] = diff
                out.append({"model": model, "kind": "vgc_vs_random", "level": level, "condition": f"vgc@{tau}",
                            "tau": float(tau), "n": len(ids), "acc_vgc": sum(a) / len(a), "acc_random": sum(b) / len(b),
                            "diff": diff, "ci_lo": lo, "ci_hi": hi, "p": sign_flip_p([x - y for x, y in zip(a, b)])})
            xs, ys = [1, 2, 3], [diffs_by_level[l] for l in ("slight", "medium", "heavy")]
            mx, my = sum(xs) / 3, sum(ys) / 3
            slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
            out.append({"model": model, "kind": "slope", "condition": f"vgc@{tau}", "tau": float(tau),
                        "slope_per_level": slope})
    tested = [r for r in out if r["kind"] == "vgc_vs_random"]
    for r, q in zip(tested, holm([r["p"] for r in tested])):
        r["p_holm"] = q
    path = RUNS / "analysis/exp3_noisy_by_level.csv"
    write(out, FIELDS, path)
    short = lambda m: m.split("-")[0]
    lines = ["# Exp 3: noisy RoTBench by noise level (test C)", "", "## Content filling by level", "",
             "| model | condition | " + " | ".join(LEVELS) + " |", "|---|---|" + "---|" * len(LEVELS)]
    acc = {(r["model"], r["condition"], r["level"]): r["acc"] for r in out if r["kind"] == "accuracy"}
    for model in models:
        for c in MAIN:
            if (model, c, "slight") in acc:
                lines.append(f"| {short(model)} | {c} | " + " | ".join(f"{acc[(model, c, l)]:.3f}" for l in LEVELS) + " |")
    lines += ["", "## VGC minus random (mean of 3 seeds), sign-flip test, Holm over all rows", "",
              "| model | τ | " + " | ".join(LEVELS) + " | slope / level |", "|---|---|" + "---|" * (len(LEVELS) + 1)]
    for model in models:
        for tau in TAUS:
            cells = [r for r in tested if r["model"] == model and r["condition"] == f"vgc@{tau}"]
            if not cells:
                continue
            slope = next(r["slope_per_level"] for r in out if r["kind"] == "slope" and r["model"] == model
                         and r["condition"] == f"vgc@{tau}")
            lines.append(f"| {short(model)} | {tau} | " + " | ".join(
                f"{r['diff']:+.3f} (Holm {r['p_holm']:.2g})" for r in cells) + f" | {slope:+.4f} |")
    path.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
