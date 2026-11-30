"""Exp 37c-oracle (no GPU): how far is the best method we have from what any choice among our stored compressions
could reach? Upper bounds from the committed per-task rows (runs/baselines/<model>/<dataset>/<condition>.jsonl).

Candidates: every stored condition except those that change the task (opaque_* hide tool names; retrieval removes
tools). For each model and dataset, the target is accuracy at least that of the uncompressed schema (none):
  best_single: the one condition with the largest task-weighted schema-token saving whose accuracy >= none's
               (what a fixed method achieves; this is our best real operating point at no loss);
  per_toolset: one condition per group of tasks that share the same tools (BFCL, RoTBench), chosen to save the most
               tokens while the group's correct count stays >= none's; a bound for a per-tool compressor;
  per_task:    for each task the cheapest condition that is correct when none is correct (any condition when none is
               wrong): an oracle that knows the answers, the loosest bound.
Savings are 1 - sum(tokens chosen) / sum(tokens none) over the tasks. These are bounds over existing conditions,
not methods: they use the labels. MetaTool sends all tools with every task, so it has no per-tool-set bound. On BFCL and noisy RoTBench
nearly every task has its own tools, so the per-tool-set bound equals the per-task one there.

    python3 examples/exp37_oracle.py  ->  runs/analysis/exp37_oracle.csv
"""
import collections, csv, glob, json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "runs/baselines"
METRIC = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
SKIP = ("opaque", "bm25", "dense", "hist_")

def load(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        out[r["id"]] = r
    return out

out = []
for m in MODELS:
    for d, metric in METRIC.items():
        folder = B / m / d
        if not (folder / "none.jsonl").exists():
            continue
        none = load(folder / "none.jsonl")
        ids = sorted(none)
        conds = {}
        for f in sorted(folder.glob("*.jsonl")):
            c = f.stem
            if c == "none" or c.startswith(SKIP):
                continue
            rows = load(f)
            if set(ids) <= set(rows):
                conds[c] = rows
        T0 = sum(none[i]["schema_tokens"] for i in ids)
        acc0 = sum(bool(none[i][metric]) for i in ids)
        # best single condition at no loss
        best, bestc = 0.0, "none"
        for c, rows in conds.items():
            if sum(bool(rows[i][metric]) for i in ids) >= acc0:
                sv = 1 - sum(rows[i]["schema_tokens"] for i in ids) / T0
                if sv > best:
                    best, bestc = sv, c
        # per-task oracle
        tot = 0
        for i in ids:
            need = bool(none[i][metric])
            cands = [none[i]["schema_tokens"]] + [r[i]["schema_tokens"] for r in conds.values() if bool(r[i][metric]) or not need]
            tot += min(cands)
        per_task = 1 - tot / T0
        # per tool-set oracle: group tasks by the uncompressed schema they send (same tools -> same none tokens and
        # the same tokens under every condition); within a group pick one condition
        per_group = None
        if d != "metatool":
            sig = {i: tuple(round(r[i]["schema_tokens"]) for r in [none] + list(conds.values())) for i in ids}
            groups = collections.defaultdict(list)
            for i in ids:
                groups[sig[i]].append(i)
            tot = 0
            for g in groups.values():
                need = sum(bool(none[i][metric]) for i in g)
                options = [sum(none[i]["schema_tokens"] for i in g)]
                for r in conds.values():
                    if sum(bool(r[i][metric]) for i in g) >= need:
                        options.append(sum(r[i]["schema_tokens"] for i in g))
                tot += min(options)
            per_group = 1 - tot / T0
            ngroups = len(groups)
        out.append({"model": m, "dataset": d, "tasks": len(ids), "conditions": len(conds), "acc_none": round(acc0 / len(ids), 4),
                    "best_single_saving": round(best, 4), "best_single": bestc,
                    "per_toolset_saving": "" if per_group is None else round(per_group, 4),
                    "toolset_groups": "" if per_group is None else ngroups,
                    "per_task_saving": round(per_task, 4)})
with open(ROOT / "runs/analysis/exp37_oracle.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out:
    print(r)
