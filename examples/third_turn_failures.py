"""Why does compression hurt RoTBench third-turn tasks whatever it removes? (TODOs.md 3, first open question.)

A third-turn task carries two earlier calls and their results in the history, and the model must take the next step:
often `finish` with an answer, sometimes another call. Every reply is put into one class, checked in this order:

    correct          CF right
    unparsed         no `Action:` / `Action Input:` dict
    repeat_call      the same action and arguments as a call already in the history
    stops_early      `finish` or `ask_to_user` where the gold answer is a tool call
    keeps_going      a tool call where the gold answer is `finish` or `ask_to_user`
    repeat_tool      a tool already called in the history, with other arguments
    wrong_tool       any other action that is not the gold one
    wrong_args       the gold action with wrong parameter names or values

Writes runs/baselines/third_turn_rates.csv: per model and dataset, over experiment 10's 23 compressed conditions,
P(lost | right under none) and P(gained | wrong under none) on each turn, the third-turn minus first-turn difference
with a 95% bootstrap interval (tasks resampled within each turn, 2,000 draws, seed 0), and the third-turn change
predicted from the first-turn rates. If the third turn were no more fragile and only more often right under `none`,
the predicted and observed changes would agree and the P(lost) difference would include 0.

Also writes runs/baselines/third_turn_failures.csv. Per model, dataset (rotbench, rotbench_noisy), condition and gold kind
(`finish` vs `call`, plus `all`), it has the share of each class over the third-turn tasks, and, for the tasks the
condition lost (right under `none`, wrong under the condition), how many fell into each class. A `compressed` row per
model and dataset pools every compressed condition, so a mode that recurs across conditions shows up even when each
condition has only a few lost tasks. It reads the stored replies only, with no model calls. Standard library only.

    python3 examples/third_turn_failures.py
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import random
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import write
from examples.summarize_baselines import ORDER
from vgc.benchmarks import load_tasks, rotbench_action

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
DATASETS = ("rotbench", "rotbench_noisy")
CLASSES = ("correct", "unparsed", "repeat_call", "stops_early", "keeps_going", "repeat_tool", "wrong_tool", "wrong_args")
TERMINAL = {"finish", "ask_to_user"}
FIELDS = (["model", "dataset", "condition", "gold", "n"] + [f"share_{c}" for c in CLASSES] + ["lost"]
          + [f"lost_{c}" for c in CLASSES[1:]] + ["gained"])
# experiment 10's 23 compressed conditions (baselines, vgc, vgc_text, drop_*), the same set for every model where run
MAIN_CONDITIONS = re.compile(r"^(no_desc|(first|last|llmlingua2)@[0-9.]+|vgc(_text)?@[0-9.]+"
                             r"|drop_(description|param_description|optional_property))$")
RATE_FIELDS = ["model", "dataset", "conditions", "n_t1", "n_t3", "acc_none_t1", "acc_none_t3", "p_lost_t1", "p_lost_t3",
               "p_lost_diff", "p_lost_diff_lo", "p_lost_diff_hi", "p_gained_t1", "p_gained_t3", "p_gained_diff",
               "p_gained_diff_lo", "p_gained_diff_hi", "predicted_t3_delta", "observed_t3_delta"]
BOOTSTRAP = 2000
SEED = 0


def history_calls(task):
    """(action, arguments) of every assistant call in the history."""
    return [rotbench_action(content) for role, content in task.history if role == "assistant"]


def gold_kind(task):
    actions = {rotbench_action(a)[0] for a in task.gold}
    return "finish" if actions & TERMINAL else "call"


def classify(task, row):
    if row["cf"]:
        return "correct"
    action, args = rotbench_action(row.get("reply") or "")
    if action is None or args is None:
        return "unparsed"
    calls = history_calls(task)
    if (action, args) in calls:
        return "repeat_call"
    kind = gold_kind(task)
    if action in TERMINAL and kind == "call":
        return "stops_early"
    if action not in TERMINAL and kind == "finish":
        return "keeps_going"
    gold_actions = {rotbench_action(a)[0] for a in task.gold}
    if action not in gold_actions:
        return "repeat_tool" if action in {a for a, _ in calls} else "wrong_tool"
    return "wrong_args"


def table(model, dataset, condition, tasks, rows, none):
    """Rows for one condition: per gold kind and `all`, the class shares and the lost tasks by class."""
    out = []
    for gold in ("all", "finish", "call"):
        ids = [i for i in tasks if gold == "all" or gold_kind(tasks[i]) == gold]
        if not ids:
            continue
        classes = {i: classify(tasks[i], rows[i]) for i in ids}
        counts = Counter(classes.values())
        lost = [i for i in ids if none[i]["cf"] and not rows[i]["cf"]]
        lost_counts = Counter(classes[i] for i in lost)
        out.append({"model": model, "dataset": dataset, "condition": condition, "gold": gold, "n": len(ids),
                    **{f"share_{c}": counts[c] / len(ids) for c in CLASSES}, "lost": len(lost),
                    **{f"lost_{c}": lost_counts[c] for c in CLASSES[1:]},
                    "gained": sum(1 for i in ids if rows[i]["cf"] and not none[i]["cf"])})
    return out


def pooled(model, dataset, per_condition):
    """Every compressed condition of one model and dataset together: lost and gained summed, shares averaged."""
    out = []
    for gold in ("all", "finish", "call"):
        group = [r for r in per_condition if r["gold"] == gold and r["condition"] != "none"]
        if not group:
            continue
        out.append({"model": model, "dataset": dataset, "condition": f"compressed ({len(group)})", "gold": gold,
                    "n": group[0]["n"],
                    **{f"share_{c}": sum(r[f"share_{c}"] for r in group) / len(group) for c in CLASSES},
                    **{k: sum(r[k] for r in group) for k in ["lost", "gained"] + [f"lost_{c}" for c in CLASSES[1:]]}})
    return out


def loss_fractions(rows_by_condition, none, ids):
    """Per task: (right under none?, share of the conditions that flip it)."""
    k = len(rows_by_condition)
    return [(bool(none[i]["cf"]), sum(bool(r[i]["cf"]) != bool(none[i]["cf"]) for r in rows_by_condition) / k)
            for i in ids]


def rate(per_task, right):
    values = [f for r, f in per_task if r == right]
    return sum(values) / len(values) if values else None


def turn_rates(model, dataset, rows_by_condition, none, samples=BOOTSTRAP, seed=SEED):
    """P(lost | right under none) and P(gained | wrong under none) per turn over the main conditions, and the third-turn
    minus first-turn difference with a bootstrap interval that resamples tasks within each turn. `predicted_t3_delta`
    applies the first-turn rates to the third turn's accuracy under none: the change expected if third-turn tasks were
    no more fragile, only more often right to begin with."""
    turns = {t: loss_fractions(rows_by_condition, none, [i for i in none if clean_turn(i) == t]) for t in ("1", "3")}
    row = {"model": model, "dataset": dataset, "conditions": len(rows_by_condition)}
    for t, per_task in turns.items():
        row[f"n_t{t}"] = len(per_task)
        row[f"acc_none_t{t}"] = sum(r for r, _ in per_task) / len(per_task)
        row[f"p_lost_t{t}"], row[f"p_gained_t{t}"] = rate(per_task, True), rate(per_task, False)
    rng = random.Random(seed)
    for name, right in (("lost", True), ("gained", False)):
        row[f"p_{name}_diff"] = row[f"p_{name}_t3"] - row[f"p_{name}_t1"]
        diffs = []
        for _ in range(samples):
            draw = {t: rng.choices(per_task, k=len(per_task)) for t, per_task in turns.items()}
            a, b = rate(draw["3"], right), rate(draw["1"], right)
            if a is not None and b is not None:
                diffs.append(a - b)
        diffs.sort()
        row[f"p_{name}_diff_lo"] = diffs[int(0.025 * len(diffs))]
        row[f"p_{name}_diff_hi"] = diffs[min(len(diffs) - 1, int(0.975 * len(diffs)))]
    base = row["acc_none_t3"]
    row["predicted_t3_delta"] = -row["p_lost_t1"] * base + row["p_gained_t1"] * (1 - base)
    row["observed_t3_delta"] = -row["p_lost_t3"] * base + row["p_gained_t3"] * (1 - base)
    return row


def clean_turn(task_id):
    return "3" if task_id.startswith("rotbench_t3_") else "1"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS, help="results root holding baselines/")
    args = parser.parse_args(argv)
    rates = []
    for dataset in DATASETS:
        for folder in sorted((args.runs / "baselines").glob(f"*/{dataset}")):
            if not (folder / "none.jsonl").exists():
                continue
            load = lambda p: {r["id"]: r for r in map(json.loads, p.read_text().splitlines())}
            none = load(folder / "none.jsonl")
            conds = [load(p) for p in sorted(folder.glob("*.jsonl")) if MAIN_CONDITIONS.match(p.stem)]
            conds = [c for c in conds if set(c) == set(none)]
            if conds and any(clean_turn(i) == "3" for i in none):
                rates.append(turn_rates(folder.parent.name, dataset, conds, none))
    rates_path = args.runs / "baselines" / "third_turn_rates.csv"
    write(rates, RATE_FIELDS, rates_path)
    print(f"Wrote {rates_path} ({len(rates)} rows)")
    out = []
    for dataset in DATASETS:
        tasks = {t.id: t for t in load_tasks(dataset, ROOT / "data") if t.id.startswith("rotbench_t3_")}
        for folder in sorted((args.runs / "baselines").glob(f"*/{dataset}")):
            model = folder.parent.name
            load = lambda c: {r["id"]: r for r in map(json.loads, (folder / f"{c}.jsonl").read_text().splitlines())}
            if not (folder / "none.jsonl").exists():
                continue
            none = load("none")
            if not all(i in none for i in tasks):
                continue
            rows = []
            for path in sorted(folder.glob("*.jsonl"), key=lambda p: (ORDER.get(p.stem, 99), p.stem)):
                cond = load(path.stem)
                if all(i in cond for i in tasks):
                    rows += table(model, dataset, path.stem, tasks, cond, none)
            out += rows + pooled(model, dataset, rows)
    path = args.runs / "baselines" / "third_turn_failures.csv"
    write(out, FIELDS, path)
    print(f"Wrote {path} ({len(out)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
