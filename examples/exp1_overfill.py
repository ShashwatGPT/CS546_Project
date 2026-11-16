"""Exp 1 (AnalysisVGC 10.3, test A): over-filling on RoTBench clean and noisy.

A call over-fills when it names a gold tool but passes parameters that the gold call for that tool does not have.
RoTBench's PI (parameter identification) fails on any extra key, so over-filling is one way a schema can hurt PI and CF.
Per task: overfill = 1 if the parsed call's action equals a gold action and its keys are not a subset of that gold call's
keys (the gold answer with the fewest extra keys is used when several share the action); extra = the number of such keys.

For none, drop_optional_property, last@0.25 and no_desc on every model with the files, it reports the over-fill rate
over all tasks and over the tasks whose tool is right (ts), and each condition against none on the same tasks: paired
difference, bootstrap 95% interval, and McNemar's exact test on the discordant tasks (a sign test). Holm over every
condition-vs-none row of this experiment as one family.

    python3 examples/exp1_overfill.py   ->  runs/analysis/exp1_overfill.csv, exp1_overfill.md
"""
from __future__ import annotations

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import RUNS, compare, holm, load_rows, write
from vgc.benchmarks import load_tasks, rotbench_action

ROOT = Path(__file__).resolve().parent.parent
DATASETS = ("rotbench", "rotbench_noisy")
CONDITIONS = ("none", "drop_optional_property", "last@0.25", "no_desc")
FIELDS = ["model", "dataset", "condition", "n", "overfill_rate", "overfill_rate_ts", "n_ts", "mean_extra_keys", "pi",
          "cf", "overfill_none", "diff", "ci_lo", "ci_hi", "test", "p", "p_holm", "gained", "lost"]


def overfill(reply, answers):
    action, args = rotbench_action(reply or "")
    if not action or not args:
        return 0, 0
    best = None
    for answer in answers:
        gold_action, gold_args = rotbench_action(answer)
        if gold_action != action or gold_args is None:
            continue
        extra = len(set(args) - set(gold_args))
        best = extra if best is None else min(best, extra)
    if best is None:
        return 0, 0
    return int(best > 0), best


def main():
    out = []
    models = sorted(p.name for p in (RUNS / "baselines").iterdir() if p.is_dir())
    for dataset in DATASETS:
        tasks = {t.id: t for t in load_tasks(dataset, ROOT / "data")}
        for model in models:
            rows = {c: load_rows(RUNS, model, dataset, c) for c in CONDITIONS}
            if rows["none"] is None:
                continue
            present = [c for c in CONDITIONS if rows[c] is not None]
            ids = sorted(set(tasks).intersection(*(rows[c] for c in present)))
            per = {}
            for c in present:
                flags = [overfill(rows[c][i].get("reply"), tasks[i].gold) for i in ids]
                per[c] = [f for f, _ in flags]
                ts = [bool(rows[c][i]["ts"]) for i in ids]
                n_ts = sum(ts)
                r = {"model": model, "dataset": dataset, "condition": c, "n": len(ids),
                     "overfill_rate": sum(per[c]) / len(ids),
                     "overfill_rate_ts": (sum(f for f, t in zip(per[c], ts) if t) / n_ts) if n_ts else float("nan"),
                     "n_ts": n_ts, "mean_extra_keys": sum(e for _, e in flags) / len(ids),
                     "pi": sum(bool(rows[c][i]["pi"]) for i in ids) / len(ids),
                     "cf": sum(bool(rows[c][i]["cf"]) for i in ids) / len(ids)}
                if c != "none":
                    a, b = [float(x) for x in per[c]], [float(x) for x in per["none"]]
                    diff, lo, hi, test, p = compare(a, b, binary=True)
                    r.update({"overfill_none": sum(b) / len(b), "diff": diff, "ci_lo": lo, "ci_hi": hi, "test": test,
                              "p": p, "gained": sum(x > y for x, y in zip(a, b)),
                              "lost": sum(x < y for x, y in zip(a, b))})
                out.append(r)
    tested = [r for r in out if "p" in r]
    for r, q in zip(tested, holm([r["p"] for r in tested])):
        r["p_holm"] = q
    path = RUNS / "analysis/exp1_overfill.csv"
    write(out, FIELDS, path)
    lines = ["# Exp 1: over-filling on RoTBench (test A)", "",
             "Over-fill = a call to a gold tool with parameters the gold call lacks. Rate over all tasks; diff vs none "
             "on the same tasks (McNemar, Holm over all rows below).", "",
             "| model | dataset | condition | over-fill | over-fill given ts | PI | CF | diff vs none | 95% CI | Holm p |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        d = (f"{r['diff']:+.3f} | [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] | {r['p_holm']:.3g}" if "p" in r
             else "— | — | —")
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['condition']} | {r['overfill_rate']:.3f} | "
                     f"{r['overfill_rate_ts']:.3f} | {r['pi']:.3f} | {r['cf']:.3f} | {d} |")
    path.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
