"""Noisy RoTBench by noise level and turn, and whether compression costs more on noisy schemas (TODOs.md 2, items 1-2).

By level (runs/baselines/rotbench_noisy_by_level.csv): per model, condition, noise level (slight, medium, heavy, union,
all) and turn (1, 3, all): TS, PI and CF, CF with a 95% bootstrap interval, the schema saving against `none` on the
same tasks, and CF's paired change against `none` on the same subset (paired 95% bootstrap interval, tasks gained and
lost, exact McNemar). Holm's correction runs per (model, level, turn) over the conditions. Failed requests (an `error`,
e.g. "token repeat limit reached") stay in and score wrong, as in summary.csv; they are counted per row.

Robustness (runs/baselines/rotbench_noise_robustness.csv): per model, condition run on both rotbench and
rotbench_noisy, turn (1, 3) and level (slight, medium, heavy, union, all), a difference of differences on CF. Every
noisy task is a perturbed copy of one clean task: noisy index i is clean index i % N (N = 105 first-turn, 70
third-turn tasks; the query is the same). Slight, medium and heavy hold two copies of each clean task, union one, so
the unit is the clean task, not the noisy copy: per clean task c,
    noisy_drop(c) = mean over c's copies at the level of (cf_condition - cf_none) on rotbench_noisy
    clean_drop(c) = cf_condition(c) - cf_none(c) on rotbench
    did(c)        = noisy_drop(c) - clean_drop(c)    (negative: the condition costs more on the noisy schemas)
with a paired bootstrap interval over clean tasks and a sign-flip permutation p-value. Level `all` averages all seven
copies of c. Holm's correction runs per (model, turn) over the conditions at level `all` (the primary family); the
per-level rows are supporting and get no p_holm. Each (model, turn, level) also has one `noise_cost` row: the mean of
c's noisy `none` copies minus clean `none`, i.e. what the noise costs without compression.
saving_clean and saving_noisy can differ (a condition need not save the same share of a noisy schema); compare drops
with that in mind.

Mixed setting: the 7B/8B clean rows (and nine of Qwen 7B's noisy baselines) ran on the Mac, the rest on Campus Cluster
(`where_*` columns, from run_meta.json). The noisy tools' atoms were judged by qwen3.5:4b-nvfp4 on CUDA, the clean
tools' atoms by qwen3.5:4b on the Mac, so VGC-family rows compare schemas scored by two builds of the judge.

A condition counts only when its file has every task that `none` has; others are listed as missing. Standard library
only.

    python3 examples/rotbench_noise.py [--models qwen2.5_7b-instruct-q8_0 ...] [--jobs 16]
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import SAMPLES, SEED, holm, load_rows, saving, sign_flip_p, write
from examples.summarize_baselines import ORDER, REPEAT_ABORTED
from vgc import stats
from vgc.baselines import parse_condition

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
LEVELS = ("slight", "medium", "heavy", "union")
TURNS = ("1", "3")
BY_LEVEL_FIELDS = ["model", "condition", "method", "level", "turn", "n", "ts", "pi", "cf", "cf_lo", "cf_hi",
                   "schema_saved", "delta", "ci_lo", "ci_hi", "gained", "lost", "mcnemar_p", "p_holm",
                   "repeat_aborted", "errors"]
ROBUST_FIELDS = ["model", "condition", "method", "comparison", "turn", "level", "n_items", "n_noisy_tasks",
                 "clean_none_cf", "clean_cond_cf", "noisy_none_cf", "noisy_cond_cf", "clean_drop", "noisy_drop", "did",
                 "ci_lo", "ci_hi", "p", "p_holm", "saving_clean", "saving_noisy", "where_clean", "where_noisy"]


def level_turn(category):
    """('heavy', '3') from 'heavy/turn3/TG'; ('union', '1') from 'union/TG'."""
    parts = category.split("/")
    return parts[0], "3" if len(parts) > 2 and parts[1] == "turn3" else "1"


def clean_turn(task_id):
    return "3" if task_id.startswith("rotbench_t3_") else "1"


def clean_id(noisy_id, sizes):
    """The clean task a noisy copy perturbs: rotbench_t3_heavy_57 -> rotbench_t3_<57 % sizes['3']>."""
    third = noisy_id.startswith("rotbench_t3_")
    index = int(noisy_id.rsplit("_", 1)[1]) % sizes["3" if third else "1"]
    return f"rotbench_{'t3_' * third}{index}"


def where(runs, model, dataset, condition):
    """'mac' or the GPU of the latest run_meta.json entry for this file; '' when there is none."""
    path = runs / "baselines" / model / "run_meta.json"
    if not path.exists():
        return ""
    found = ""
    for entry in json.loads(path.read_text()).get("runs", []):
        if entry.get("dataset") == dataset and entry.get("condition") == condition:
            found = (entry.get("slurm") or {}).get("gpu") or "mac"
    return found


def cf(rows, ids):
    return [float(bool(rows[i]["cf"])) for i in ids]


def mean(values):
    return sum(values) / len(values)


def by_level(model, condition, rows, none):
    """One row per (level, turn) of rotbench_noisy, including `all`, for one condition."""
    groups = {}
    for i in none:  # task order of the none file
        level, turn = level_turn(none[i]["category"])
        for key in ((level, turn), (level, "all"), ("all", turn), ("all", "all")):
            groups.setdefault(key, []).append(i)
    out = []
    for (level, turn), ids in sorted(groups.items(), key=lambda kv: ((LEVELS + ("all",)).index(kv[0][0]), kv[0][1])):
        after, before = cf(rows, ids), cf(none, ids)
        lo, hi = stats.bootstrap_ci(after)
        row = {"model": model, "condition": condition, "method": parse_condition(condition)[0], "level": level,
               "turn": turn, "n": len(ids), "ts": mean([float(bool(rows[i]["ts"])) for i in ids]),
               "pi": mean([float(bool(rows[i]["pi"])) for i in ids]), "cf": mean(after), "cf_lo": lo, "cf_hi": hi,
               "schema_saved": saving(rows, none, ids), "delta": mean(after) - mean(before),
               "repeat_aborted": sum(REPEAT_ABORTED in (rows[i].get("error") or "") for i in ids),
               "errors": sum(rows[i].get("error") is not None for i in ids)}
        if condition != "none":
            gained = sum(1 for a, b in zip(after, before) if a > b)
            lost = sum(1 for a, b in zip(after, before) if a < b)
            row["ci_lo"], row["ci_hi"] = stats.paired_delta_ci(after, before, samples=SAMPLES, seed=SEED)
            row["gained"], row["lost"], row["mcnemar_p"] = gained, lost, stats.mcnemar(gained, lost)
        out.append(row)
    return out


def robustness(model, condition, noisy, noisy_none, clean, clean_none, where_clean, where_noisy):
    """Difference-of-differences rows (or noise_cost rows for `none`), clustered by clean task."""
    sizes = {t: sum(clean_turn(i) == t for i in clean_none) for t in TURNS}
    copies = {}  # (level, clean id) -> noisy ids
    for i in noisy_none:
        c = clean_id(i, sizes)
        if c not in clean_none:
            raise ValueError(f"{model}: noisy task {i} maps to {c}, which the clean run does not have")
        level, _ = level_turn(noisy_none[i]["category"])
        copies.setdefault((level, c), []).append(i)
        copies.setdefault(("all", c), []).append(i)
    is_none = condition == "none"
    out = []
    for turn in TURNS:
        items = [c for c in clean_none if clean_turn(c) == turn]
        for level in LEVELS + ("all",):
            cells = [c for c in items if (level, c) in copies]
            if not cells:
                continue
            noisy_ids = [i for c in cells for i in copies[(level, c)]]
            per_item = lambda rows, c: mean(cf(rows, copies[(level, c)]))
            if is_none:  # what the noise costs without compression
                a = [per_item(noisy_none, c) for c in cells]
                b = [float(bool(clean_none[c]["cf"])) for c in cells]
            else:
                a = [per_item(noisy, c) - per_item(noisy_none, c) for c in cells]
                b = [float(bool(clean[c]["cf"])) - float(bool(clean_none[c]["cf"])) for c in cells]
            did = [x - y for x, y in zip(a, b)]
            lo, hi = stats.paired_delta_ci(a, b, samples=SAMPLES, seed=SEED)
            out.append({
                "model": model, "condition": condition, "method": parse_condition(condition)[0],
                "comparison": "noise_cost" if is_none else "did", "turn": turn, "level": level,
                "n_items": len(cells), "n_noisy_tasks": len(noisy_ids),
                "clean_none_cf": mean(cf(clean_none, cells)), "clean_cond_cf": mean(cf(clean, cells)),
                "noisy_none_cf": mean(cf(noisy_none, noisy_ids)), "noisy_cond_cf": mean(cf(noisy, noisy_ids)),
                "clean_drop": None if is_none else mean(b), "noisy_drop": None if is_none else mean(a),
                "did": mean(did), "ci_lo": lo, "ci_hi": hi, "p": sign_flip_p(did),
                "saving_clean": saving(clean, clean_none, cells), "saving_noisy": saving(noisy, noisy_none, noisy_ids),
                "where_clean": where_clean, "where_noisy": where_noisy})
    return out


def complete(rows, none):
    return rows is not None and set(rows) == set(none)


def analyze(args):
    """All rows of one (model, condition): its by-level rows and, when the clean run has it too, its robustness rows."""
    runs, model, condition = args
    noisy_none = load_rows(runs, model, "rotbench_noisy", "none")
    noisy = load_rows(runs, model, "rotbench_noisy", condition)
    if not complete(noisy, noisy_none):
        return [], [], [f"{model} rotbench_noisy {condition}: incomplete"]
    levels = by_level(model, condition, noisy, noisy_none)
    clean_none = load_rows(runs, model, "rotbench", "none")
    clean = load_rows(runs, model, "rotbench", condition)
    if clean_none is None or not complete(clean, clean_none):
        return levels, [], [f"{model} rotbench {condition}: missing or incomplete (no robustness rows)"]
    robust = robustness(model, condition, noisy, noisy_none, clean, clean_none,
                        where(runs, model, "rotbench", condition), where(runs, model, "rotbench_noisy", condition))
    return levels, robust, []


def add_holm(rows, family, eligible, p_field):
    groups = {}
    for r in rows:
        if eligible(r):
            groups.setdefault(family(r), []).append(r)
    for group in groups.values():
        for r, p in zip(group, holm([r[p_field] for r in group])):
            r["p_holm"] = p


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS, help="results root holding baselines/")
    parser.add_argument("--models", nargs="*", help="limit to these model folders")
    parser.add_argument("--jobs", type=int, default=min(16, os.cpu_count() or 1))
    args = parser.parse_args(argv)
    models = sorted(p.parent.parent.name for p in (args.runs / "baselines").glob("*/rotbench_noisy/none.jsonl"))
    if args.models:
        models = [m for m in models if m in args.models]
    if not models:
        raise SystemExit(f"no rotbench_noisy runs under {args.runs / 'baselines'}")
    work = [(args.runs, m, p.stem) for m in models
            for p in sorted((args.runs / "baselines" / m / "rotbench_noisy").glob("*.jsonl"),
                            key=lambda p: (ORDER.get(p.stem, 99), p.stem))]
    levels, robust, missing = [], [], []
    if args.jobs > 1:
        with ProcessPoolExecutor(args.jobs) as pool:
            results = list(pool.map(analyze, work))
    else:
        results = [analyze(w) for w in work]
    for lv, rb, ms in results:
        levels += lv
        robust += rb
        missing += ms
    add_holm(levels, lambda r: (r["model"], r["level"], r["turn"]), lambda r: r["condition"] != "none", "mcnemar_p")
    add_holm(robust, lambda r: (r["model"], r["turn"]),
             lambda r: r["comparison"] == "did" and r["level"] == "all", "p")
    out = args.runs / "baselines"
    write(levels, BY_LEVEL_FIELDS, out / "rotbench_noisy_by_level.csv")
    write(robust, ROBUST_FIELDS, out / "rotbench_noise_robustness.csv")
    headline = [{k: r[k] for k in ("model", "condition", "turn", "clean_drop", "noisy_drop", "did", "p_holm")}
                for r in robust if r.get("p_holm") is not None and r["p_holm"] < 0.05]
    print("Robustness, level all, Holm p < 0.05 (did < 0: costs more on noisy schemas):")
    print(stats.to_markdown(headline))
    if missing:
        print("\nMissing or incomplete:\n" + "\n".join(f"  {m}" for m in missing))
    print(f"\nWrote {out / 'rotbench_noisy_by_level.csv'} ({len(levels)} rows) and "
          f"{out / 'rotbench_noise_robustness.csv'} ({len(robust)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
