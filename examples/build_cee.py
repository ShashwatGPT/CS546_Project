"""VGC-CEE tables from the behavioural harms (examples/score_cee.py; AnalysisVGC Section 10, Exp 16; no model calls).

    vgccee@<s>    VGC-CEE (rule-only component 1): vgc_kind_b's eligible atoms (tool and parameter descriptions; enums,
                  defaults and optional properties are never deleted) are deleted in order of behavioural harm per
                  token, lowest first (vgc.cee.deletion_order), under VGC's parent/child rules, until the dataset's
                  schema saving is s. Savings s are Exp 6's, so vgccee@s pairs directly with vgcs_text@s and
                  vgcs_kind_b@s: RoTBench and noisy RoTBench 0.11/0.22/0.33, MetaTool 0.14/0.29, BFCL 0.07/0.13.

Matching is examples/build_tier1.py's (match_dataset: each tool starts at the step closest to its own target, then
single steps until the dataset's saving is within 0.1 pp), as for budget-matched VGC. An atom's tokens are the tool's
schema tokens in its home dataset's tool block minus those with the atom deleted. Achieved savings must be within
0.5 pp of the target; a target no order reaches is skipped and reported. Targets and achieved savings go to
runs/vgc/<model>/cee_matching.json.

Appends to runs/vgc/<model>/compressed_tools_extra*.json and token_counts_extra*.json (vgc/shards.py) under the same
per-model build lock as the other build scripts; entries already there must come out unchanged. Needs transformers
(.venv-baselines).

    .venv-baselines/bin/python examples/build_cee.py --models qwen2.5:7b-instruct-q8_0 llama3.1:8b-instruct-q8_0
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.build_tier1 import Tokens, changed_entries, match_dataset, ordered_deletion, write_json
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, shards
from vgc import cee
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
SAVINGS = {"rotbench": (0.11, 0.22, 0.33), "rotbench_noisy": (0.11, 0.22, 0.33), "metatool": (0.14, 0.29),
           "bfcl": (0.07, 0.13)}  # Exp 6's budgets (examples/build_next_round.py)
METHOD = "vgccee"
TOLERANCE = 0.005


def ordered_steps(schema, atoms, order, atomizer):
    """Distinct compressed schemas along `order` (0 deletions first), under VGC's parent/child rules."""
    seen, schemas = [], []
    for k in range(len(order) + 1):
        deleted = ordered_deletion(atoms, order, k)
        key = tuple(sorted((a.path, a.kind) for a in deleted))
        if seen and key == seen[-1]:
            continue
        seen.append(key)
        schemas.append(atomizer.delete(schema, deleted).to_dict())
    return schemas


def build(model, args, atomizer, tools, tasks, home, base_counts):
    folder = RUNS / "vgc" / slug(model)
    label = tokenizer_label(model)
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
    tokens = Tokens(tokenizer)
    harms = {}
    for d in DATASETS:
        for r in (r for p in sorted(folder.glob(f"cee_harm_{d}.*jsonl")) for r in read_lines(p)):
            harms[r["fingerprint"]] = {atom_from(h["atom"]): h["harm"] for h in r["harms"]}
    old = shards.load(folder, "compressed_tools_extra")
    table, matching, skipped = {}, {}, []

    steps_of = {}
    for fp, h in harms.items():
        if fp not in tools:
            continue
        tool, d = tools[fp][0], home[fp]
        schema = ToolSchema(tool)
        full = tokens(d, tool)
        size = lambda a: max(full - tokens(d, atomizer.delete(schema, [a]).to_dict()), 1)
        order = cee.deletion_order(h, size)
        steps_of[fp] = ordered_steps(schema, list(h), order, atomizer)

    by_saving = {}
    for d, ss in SAVINGS.items():
        if d in args.datasets:
            for v in ss:
                by_saving.setdefault(v, []).append(d)
    for s_target, datasets in sorted(by_saving.items()):
        name = f"{METHOD}@{s_target:g}"
        chosen = {}
        for d in datasets:
            uses = {}
            for t in tasks[d]:
                for tool in t.tools:
                    fp = ToolSchema(tool).fingerprint()
                    uses[fp] = uses.get(fp, 0) + 1
            mine = [fp for fp in uses if home[fp] == d]
            lacking = [fp for fp in uses if fp not in steps_of or (home[fp] != d and fp not in chosen)]
            if lacking:
                skipped.append(f"{d} {name}: {len(lacking)} tools have no harm scores (or their home dataset is not "
                               f"built)")
                continue
            steps = {fp: {"schemas": steps_of[fp]} for fp in mine}
            for fp in mine:
                schemas, want = steps_of[fp], (1 - s_target) * tokens(d, steps_of[fp][0])
                steps[fp]["start"] = min(range(len(schemas)), key=lambda k: (abs(tokens(d, schemas[k]) - want), k))
            steps["_fixed"] = sum(tokens(d, steps_of[fp][chosen[fp]]) * n for fp, n in uses.items() if fp not in mine)
            steps["_original"] = sum(tokens(d, tools[fp][0]) * n for fp, n in uses.items())
            target = (1 - s_target) * steps["_original"]
            chosen.update(match_dataset(d, mine, uses, steps, target, tokens, random.Random(f"match:{name}:{d}")))
        if chosen:
            table[name] = {fp: steps_of[fp][k] for fp, k in chosen.items()}

    # Token counts, exactly as examples/build_tier1.py counts them
    counts = {}
    for d in args.datasets:
        counts[d] = {}
        for condition in table:
            if any(ToolSchema(tool).fingerprint() not in table[condition] for t in tasks[d] for tool in t.tools):
                continue
            rows = {}
            for task in tasks[d]:
                # as run_baselines.task_tools does for a table condition (no view change)
                view, compressed = task, [table[condition][ToolSchema(t).fingerprint()] for t in task.tools]
                system, user = messages(view, compressed)
                rows[task.id] = [len(tokenizer.encode(tool_block(view, compressed))),
                                 len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                 + sum(len(tokenizer.encode(c)) for _, c in task.history)]
            counts[d][condition] = rows

    for d in args.datasets:
        none = sum(r[0] for r in base_counts[label][d]["none"].values())
        for c in list(counts[d]):
            target, got = float(c.partition("@")[2]), 1 - sum(r[0] for r in counts[d][c].values()) / none
            if target not in SAVINGS[d]:
                del counts[d][c]  # e.g. vgccee@0.07 (BFCL's) is not a MetaTool budget
                continue
            matching.setdefault(d, {})[c] = {"target": target, "achieved": round(got, 5),
                                             "gap_pp": round(100 * (got - target), 3)}
            if abs(got - target) > TOLERANCE:
                skipped.append(f"{d} {c}: saving {got:.4f}, target {target:.4f} (not reachable)")
                del counts[d][c]
                matching[d][c]["skipped"] = True

    changed = changed_entries(old, table)
    if changed:
        raise SystemExit(f"{model}: {len(changed)} existing entries would change, e.g. {changed[:3]}")
    for c in old:
        table.setdefault(c, {}).update({fp: v for fp, v in old[c].items() if fp not in table[c]})
    for d, by_condition in shards.load(folder, "token_counts_extra", depth=2).items():
        for c, rows in by_condition.items():
            if d in counts and c in counts[d] and counts[d][c] != rows:
                raise SystemExit(f"{model}: token counts of {d}/{c} would change")
            counts.setdefault(d, {}).setdefault(c, rows)
    shards.write(folder, "compressed_tools_extra", table, ensure_ascii=False)
    shards.write(folder, "token_counts_extra", counts, depth=2)
    path = folder / "cee_matching.json"
    merged = json.loads(path.read_text()) if path.exists() else {}
    for d, by_name in matching.items():
        merged.setdefault(d, {}).update(by_name)
    write_json(path, merged, indent=2)
    for d, by_name in matching.items():
        kept = [v for v in by_name.values() if not v.get("skipped")]
        if kept:
            print(f"{model} {d}: {len(kept)} matched, largest gap {max(abs(v['gap_pp']) for v in kept):.2f} pp")
    for line in skipped:
        print(f"{model}: skipped {line}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    parser.add_argument("--models", nargs="+", required=True)
    args = parser.parse_args(argv)
    atomizer = ToolSchemaAtomizer()
    tools = unique_tools(args.datasets)
    tasks = {d: load_tasks(d, ROOT / "data") for d in args.datasets}
    home = {}
    for d in DATASETS:  # the same home as examples/score_cee.py: the first of DATASETS that holds the tool
        for t in load_tasks(d, ROOT / "data") if d not in tasks else tasks[d]:
            for tool in t.tools:
                home.setdefault(ToolSchema(tool).fingerprint(), d)
    base_counts = json.loads((ROOT / "data/baselines/token_counts.json").read_text())
    for model in args.models:
        with (RUNS / "vgc" / slug(model) / ".build.lock.tmp").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            build(model, args, atomizer, tools, tasks, home, base_counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
