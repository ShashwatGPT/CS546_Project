"""Exp 33 tables: `vgc_greedy@τ` from the greedy deletion paths of examples/score_vgc_greedy.py, and how the paths
differ from the independent rule.

`vgc_greedy@τ` is the schema after the steps of the path that come before the first step scoring below τ. Appends to
runs/vgc/<model>/compressed_tools_extra*.json and token_counts_extra*.json (vgc/shards.py); entries already there
must come out unchanged. Writes runs/vgc/<model>/greedy_stats.json: per τ, schema-token savings of `vgc@τ` and
`vgc_greedy@τ`, and of the atoms the independent rule deletes, the share the greedy path keeps (the atoms that pass
alone but fail once others are gone). Needs transformers (.venv-baselines).

    .venv-baselines/bin/python examples/build_greedy.py --models qwen2.5:7b-instruct-q8_0 llama3.1:8b-instruct-q8_0
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.build_tier1 import changed_entries, write_json
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, shards
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
TAUS = HYPERPARAMETERS.vgc_eval_taus


def build(model, dataset, dry_run):
    folder = RUNS / "vgc" / slug(model)
    tools = unique_tools([dataset])
    paths = {}
    for file in sorted((folder / "greedy").glob(f"{dataset}.s*of*.jsonl")):
        for row in read_lines(file):
            paths[row["fingerprint"]] = row
    missing = set(tools) - set(paths)
    if missing:
        raise SystemExit(f"{model}: {len(missing)} tools of {dataset} have no greedy path")
    table = {f"vgc_greedy@{tau:g}": {} for tau in TAUS}
    steps_taken = {f"{tau:g}": 0 for tau in TAUS}
    for fp, (tool, _) in tools.items():
        for tau in TAUS:
            schema = tool
            for step in paths[fp]["steps"]:
                if step["score"] < tau:
                    break
                schema = step["schema"]
                steps_taken[f"{tau:g}"] += 1
            table[f"vgc_greedy@{tau:g}"][fp] = ToolSchema(schema).to_dict()

    label = tokenizer_label(model)
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
    tasks = load_tasks(dataset, DATA)
    independent = json.loads((folder / "compressed_tools.json").read_text(encoding="utf-8"))
    counts = {dataset: {}}
    block = lambda t: len(tokenizer.encode(json.dumps(t, ensure_ascii=False)))
    stats = {"model": model, "dataset": dataset, "tools": len(tools), "floor": min(TAUS), "by_tau": {},
             "rescored_atoms": sum(p["rescored"] for p in paths.values()),
             "failures": sum(p["failures"] for p in paths.values())}
    none = sum(block(t) for t, _ in tools.values())
    for condition, by_tool in table.items():
        rows = {}
        for task in tasks:
            compressed = [by_tool[ToolSchema(t).fingerprint()] for t in task.tools]
            system, user = messages(task, compressed)
            rows[task.id] = [len(tokenizer.encode(tool_block(task, compressed))),
                             len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                             + sum(len(tokenizer.encode(c)) for _, c in task.history)]
        counts[dataset][condition] = rows
        tau = condition.split("@")[1]
        ind = independent[f"vgc@{tau}"]
        g = sum(block(by_tool[fp]) for fp in tools)
        i = sum(block(ind[fp]) for fp in tools)
        same = sum(by_tool[fp] == ind[fp] for fp in tools)
        stats["by_tau"][tau] = {"greedy_saving": round(1 - g / none, 5), "independent_saving": round(1 - i / none, 5),
                                "greedy_steps": steps_taken[tau], "tools_same_schema": same,
                                "tools_greedy_keeps_more": sum(block(by_tool[fp]) > block(ind[fp]) for fp in tools),
                                "tools_greedy_keeps_less": sum(block(by_tool[fp]) < block(ind[fp]) for fp in tools)}
    old = shards.load(folder, "compressed_tools_extra")
    changed = changed_entries(old, table)
    if changed:
        raise SystemExit(f"{model}: {len(changed)} existing entries would change, e.g. {changed[:3]}")
    for c in old:
        if c in table:
            table[c].update({fp: v for fp, v in old[c].items() if fp not in table[c]})
    for d, by_condition in shards.load(folder, "token_counts_extra", depth=2).items():
        for c, rows in by_condition.items():
            if d in counts and c in counts[d] and counts[d][c] != rows:
                raise SystemExit(f"{model}: token counts of {d}/{c} would change")
    if not dry_run:
        shards.write(folder, "compressed_tools_extra", table, ensure_ascii=False)
        shards.write(folder, "token_counts_extra", counts, depth=2)
        write_json(folder / "greedy_stats.json", stats, indent=2)
    print(model, json.dumps(stats["by_tau"]), flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--dataset", default="bfcl", choices=DATASETS)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    for model in args.models:
        with (RUNS / "vgc" / slug(model) / ".build.lock.tmp").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            build(model, args.dataset, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
