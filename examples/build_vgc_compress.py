"""Exp 34 tables from examples/score_vgc_compress.py:

    vgc_ll@τ    every whole description is replaced by its most aggressive LLMLingua-2 candidate whose expansion scored
                at least τ; a description with none keeps its text. Enums, defaults and optional properties stay.
    vgc_lld@τ   the same, and a description whose own deletion score (runs/vgc/<model>/scores.jsonl) is at least τ
                is deleted instead.

Appends to runs/vgc/<model>/compressed_tools_extra*.json and token_counts_extra*.json (vgc/shards.py); entries
already there must come out unchanged. Savings and the share of descriptions at each rate go to
runs/vgc/<model>/compress_stats.json. Needs transformers (.venv-baselines).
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
from examples.score_vgc import atom_from, read_lines, unique_tools
from examples.score_vgc_compress import RATES, lingua_table, replaced
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, shards
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block
from vgc.judges import atom_value

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
TAUS = (0.8, 0.5)


def build(model, datasets, dry_run):
    folder = RUNS / "vgc" / slug(model)
    atomizer, lingua = ToolSchemaAtomizer(), lingua_table()
    tools = unique_tools(datasets)
    rows = {r["fingerprint"]: r for f in sorted((folder / "compress").glob("s*of*.jsonl")) for r in read_lines(f)}
    missing = set(tools) - set(rows)
    if missing:
        raise SystemExit(f"{model}: {len(missing)} tools have no compression scores")
    deletion = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in tools}
    table = {f"{m}@{tau:g}": {} for m in ("vgc_ll", "vgc_lld") for tau in TAUS}
    chosen = {c: {} for c in table}
    for fp, (tool, _) in tools.items():
        schema = ToolSchema(tool)
        for condition in table:
            method, tau = condition.split("@")[0], float(condition.split("@")[1])
            data, drop = schema, []
            for row in rows[fp]["atoms"]:
                atom = atom_from(row["atom"])
                if method == "vgc_lld" and deletion[fp].get(atom, 0.0) >= tau:
                    drop.append(atom)
                    pick = "deleted"
                else:
                    pick = next((r for r in map("{:g}".format, RATES) if row["scores"].get(r, -1.0) >= tau), "kept")
                    if pick != "kept":
                        text = atom_value(schema, atom)
                        data = ToolSchema(replaced(data, atom, lingua[float(pick)].get(text, text).strip()))
                chosen[condition][pick] = chosen[condition].get(pick, 0) + 1
            table[condition][fp] = atomizer.delete(data, drop).to_dict()

    label = tokenizer_label(model)
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
    base = json.loads((DATA / "baselines/token_counts.json").read_text())[label]
    counts, stats = {}, {"model": model, "rates": list(RATES), "choices": chosen, "saving": {},
                         "failures": sum(r["failures"] for r in rows.values())}
    for d in datasets:
        counts[d] = {}
        none = sum(r[0] for r in base[d]["none"].values())
        for condition, by_tool in table.items():
            out = {}
            for task in load_tasks(d, DATA):
                compressed = [by_tool[ToolSchema(t).fingerprint()] for t in task.tools]
                system, user = messages(task, compressed)
                out[task.id] = [len(tokenizer.encode(tool_block(task, compressed))),
                                len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                + sum(len(tokenizer.encode(c)) for _, c in task.history)]
            counts[d][condition] = out
            stats["saving"].setdefault(d, {})[condition] = round(1 - sum(r[0] for r in out.values()) / none, 5)
    old = shards.load(folder, "compressed_tools_extra")
    changed = changed_entries(old, table)
    if changed:
        raise SystemExit(f"{model}: {len(changed)} existing entries would change, e.g. {changed[:3]}")
    for c in old:
        if c in table:
            table[c].update({fp: v for fp, v in old[c].items() if fp not in table[c]})
    for d, by_condition in shards.load(folder, "token_counts_extra", depth=2).items():
        for c, r in by_condition.items():
            if d in counts and c in counts[d] and counts[d][c] != r:
                raise SystemExit(f"{model}: token counts of {d}/{c} would change")
    if not dry_run:
        shards.write(folder, "compressed_tools_extra", table, ensure_ascii=False)
        shards.write(folder, "token_counts_extra", counts, depth=2)
        write_json(folder / "compress_stats.json", stats, indent=2)
    print(model, json.dumps(stats["saving"]), json.dumps(chosen), flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--datasets", nargs="+", default=["metatool", "bfcl", "rotbench"], choices=DATASETS)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    for model in args.models:
        with (RUNS / "vgc" / slug(model) / ".build.lock.tmp").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            build(model, args.datasets, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
