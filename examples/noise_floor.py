"""Noise floor: how often the same model gives a different verdict on a byte-identical prompt (no model calls).

Rows store no prompt, so each row's prompt is rebuilt as examples/run_baselines.py builds it (task_view, messages,
history_messages; the same tables) and hashed (SHA-256 of system, user and history). Two conditions of one model and
dataset whose prompts for a task hash the same are an identical pair: E14's hist_* on tasks without history, τ points
whose tables coincide for a task, conditions that leave a task's tools unchanged, and so on. The request is the same
(temperature 0, fixed seed, one max_tokens per dataset), so any difference is the server's nondeterminism (batching,
GPU kernels, a different machine).

Where each condition ran comes from run_meta.json: a run without `slurm` is the Mac; on the cluster, (node, GPU). A
condition whose rows came from runs in more than one place is `mixed`. Each pair of conditions gets a setting:
same_node (one cluster node and GPU), different_node, mac (both on the Mac), mac_vs_cluster, or mixed.

    runs/baselines/noise_floor.csv          per model, dataset and condition pair: n_identical, flips (main metric
                                            differs), replies_differ, server_tokens_differ (the server's prompt token
                                            count differs: a check on the rebuilt prompts, expected 0 except for rows
                                            whose count is missing), flip_rate, acc_a, acc_b, diff
    runs/baselines/noise_floor_summary.csv  per model, dataset and setting, pooled over pairs (pairs share tasks, so
                                            these are not independent)

Rows with a request error are left out. Conditions whose prompts cannot be rebuilt (a table missing) are skipped and
listed. Needs no third-party packages.

    python3 examples/noise_floor.py
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.run_baselines import task_view
from vgc import shards
from vgc.baselines import TABLE_METHODS, parse_condition
from vgc.benchmarks import history_messages, load_tasks, messages

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
FIELDS = ["model", "dataset", "metric", "cond_a", "cond_b", "where_a", "where_b", "setting", "n_identical", "flips",
          "replies_differ", "server_tokens_differ", "flip_rate", "acc_a", "acc_b", "diff"]
SUMMARY_FIELDS = ["model", "dataset", "metric", "setting", "condition_pairs", "n_identical", "flips", "replies_differ",
                  "flip_rate"]


def tables(model_slug):
    """{condition: table} and nothing else: the same files examples/run_baselines.py reads (token counts not needed)."""
    table = json.loads((ROOT / "data/baselines/compressed_text.json").read_text(encoding="utf-8"))
    extra = RUNS / "text_baselines/compressed_text_extra.json"
    if extra.exists():
        table.update(json.loads(extra.read_text(encoding="utf-8")))
    vgc_dir = RUNS / "vgc" / model_slug
    if (vgc_dir / "compressed_tools.json").exists():
        table.update(json.loads((vgc_dir / "compressed_tools.json").read_text(encoding="utf-8")))
        table.update(shards.load(vgc_dir, "compressed_tools_extra"))
    return table


def where(meta, dataset, condition):
    """'mac', 'node|gpu', or 'mixed' for the runs that wrote this condition's rows."""
    places = {("mac" if "slurm" not in r else f"{r['slurm']['node'].split('.')[0]}|{r['slurm'].get('gpu')}")
              for r in meta.get("runs", []) if r["dataset"] == dataset and r["condition"] == condition}
    return places.pop() if len(places) == 1 else ("mixed" if places else "unknown")


def setting(a, b):
    if "mixed" in (a, b) or "unknown" in (a, b):
        return "mixed"
    if a == b == "mac":
        return "mac"
    if "mac" in (a, b):
        return "mac_vs_cluster"
    return "same_node" if a == b else "different_node"


def prompt_hash(task, condition, table):
    view, tools = task_view(task, condition, table)
    system, user = messages(view, tools)
    text = json.dumps([system, user, history_messages(task)], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def analyse(folder, skipped):
    model_slug = folder.name
    meta = json.loads((folder / "run_meta.json").read_text()) if (folder / "run_meta.json").exists() else {}
    table = tables(model_slug)
    out = []
    for dataset, metric in MAIN.items():
        if not (folder / dataset).is_dir():
            continue
        tasks = {t.id: t for t in load_tasks(dataset, ROOT / "data")}
        rows, groups = {}, defaultdict(lambda: defaultdict(list))  # condition -> {id: row}; task -> hash -> [conds]
        for path in sorted((folder / dataset).glob("*.jsonl")):
            condition = path.stem
            try:
                parse_condition(condition)
                kept = {}
                for line in path.read_text(encoding="utf-8").splitlines():
                    r = json.loads(line)
                    if r.get("error") is None and r["id"] in tasks:
                        kept[r["id"]] = r
                hashes = {i: prompt_hash(tasks[i], condition, table) for i in kept}
            except (KeyError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
                skipped.append(f"{model_slug} {dataset}/{condition}: {type(exc).__name__} {str(exc)[:60]}")
                continue
            rows[condition] = kept
            for i, h in hashes.items():
                groups[i][h].append(condition)
        pairs = defaultdict(list)  # (cond_a, cond_b) -> [task ids with identical prompts]
        for i, by_hash in groups.items():
            for conds in by_hash.values():
                for a, b in combinations(sorted(conds), 2):
                    pairs[a, b].append(i)
        for (a, b), ids in sorted(pairs.items()):
            xa, xb = ([float(rows[c][i][metric]) for i in ids] for c in (a, b))
            flips = sum(x != y for x, y in zip(xa, xb))
            wa, wb = where(meta, dataset, a), where(meta, dataset, b)
            out.append({"model": model_slug, "dataset": dataset, "metric": metric, "cond_a": a, "cond_b": b,
                        "where_a": wa, "where_b": wb, "setting": setting(wa, wb), "n_identical": len(ids),
                        "flips": flips, "replies_differ": sum(rows[a][i]["reply"] != rows[b][i]["reply"] for i in ids),
                        "server_tokens_differ": sum(rows[a][i].get("server_prompt_tokens") != rows[b][i].get(
                            "server_prompt_tokens") for i in ids),
                        "flip_rate": flips / len(ids), "acc_a": sum(xa) / len(ids), "acc_b": sum(xb) / len(ids),
                        "diff": (sum(xa) - sum(xb)) / len(ids)})
        print(f"{model_slug} {dataset}: {len(rows)} conditions, {len(pairs)} identical pairs", flush=True)
    return out


def summarise(rows):
    acc = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        for s in (r["setting"], "all"):
            a = acc[r["model"], r["dataset"], r["metric"], s]
            a[0] += 1
            a[1] += r["n_identical"]
            a[2] += r["flips"]
            a[3] += r["replies_differ"]
    return [{"model": m, "dataset": d, "metric": metric, "setting": s, "condition_pairs": a[0], "n_identical": a[1],
             "flips": a[2], "replies_differ": a[3], "flip_rate": a[2] / a[1]}
            for (m, d, metric, s), a in sorted(acc.items())]


def write(rows, fields, path):
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()})
    tmp.replace(path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="+", help="model folder names under runs/baselines (default: all)")
    args = parser.parse_args(argv)
    folders = [p for p in sorted((RUNS / "baselines").iterdir()) if p.is_dir()
               and (not args.models or p.name in args.models)]
    rows, skipped = [], []
    for folder in folders:
        rows += analyse(folder, skipped)
    write(rows, FIELDS, RUNS / "baselines/noise_floor.csv")
    summary = summarise(rows)
    write(summary, SUMMARY_FIELDS, RUNS / "baselines/noise_floor_summary.csv")
    for r in summary:
        print(f"  {r['model'][:12]:12} {r['dataset']:14} {r['setting']:15} pairs {r['condition_pairs']:5} "
              f"n {r['n_identical']:7} flips {r['flips']:6} rate {r['flip_rate']:.4f}")
    for line in skipped:
        print(f"  skipped {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
