"""Next-round tables from the stored VGC scores (AnalysisVGC Section 10.3, 2026-11-15; no model calls).

    vgcs_text@<s>       Exp 6: budget-matched text-only VGC. Description atoms (VGC_TEXT_KINDS) are deleted in order of
                        score, highest first, until the dataset's schema saving is s.
    vgcs_kind_b@<s>     Exp 6: the same over vgc_kind_b's atoms (descriptions and parameter descriptions), ordered by
                        score minus that kind's vgc_kind_b threshold (0.8 / 0.9), so its first deletions are vgc_kind_b's.
                        Savings s: RoTBench and noisy RoTBench 0.11/0.22/0.33, MetaTool 0.14/0.29, BFCL 0.07/0.13.
    vgc_kind_d03/_d06/_d07  Exp 7: vgc_kind with tool descriptions at τ = 0.3/0.6/0.7, parameter descriptions at 0.9.
    easytool_last@<r>   Exp 9: the cached EASYTOOL rewrite, then last-k (r = 0.75, 0.5) of each rewritten description,
                        counted with the truncation tokenizer like the other baselines.
    vgc_kind_b_dropopt  Exp 13: vgc_kind_b's deletions plus every optional property (RoTBench clean and noisy).
    random_ns@<τ>_s<k>  Exp 14 (BFCL, large models): random deletion (seed k) of the atoms vgc_keepstruct@τ may delete
                        (no enum, enum value or default, nor a property holding one) until the saving matches it.
    bm25top<k>, dense<k>    Exp 10 (MetaTool, token counts only): k in {3, 20, 40}; dense k > 10 reads
                        runs/text_baselines/dense_retrieval_40.json (examples/build_dense_retrieval.py --depth 40).

Ordered deletions use examples/build_tier1.py's machinery (ordered_deletion: VGC's parent/child rules with the order
standing in for the score; match_dataset: per-tool start, then single steps until the dataset's saving is within
0.1 pp). Achieved savings must be within 0.5 pp of their targets; a target no order can reach is skipped and reported.
Targets and achieved savings go to runs/vgc/<model>/next_round_matching.json.

Appends to runs/vgc/<model>/compressed_tools_extra*.json and token_counts_extra*.json (vgc/shards.py); entries
already there must come out unchanged. Needs transformers (.venv-baselines).

    .venv-baselines/bin/python examples/build_next_round.py --models qwen2.5:7b-instruct-q8_0 ...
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
from examples.build_tier1 import (DESCRIPTION_KINDS, KIND_TAUS, PARAM_KINDS, Tokens, changed_entries, match_dataset,
                                  ordered_deletion, write_json)
from examples.run_baselines import slug, task_view, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at, shards
from vgc.baselines import STRUCT_KINDS, VGC_TEXT_KINDS, map_descriptions, truncate
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block
from vgc.core import coarsest, is_within

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
SAVINGS = {"rotbench": (0.11, 0.22, 0.33), "rotbench_noisy": (0.11, 0.22, 0.33), "metatool": (0.14, 0.29),
           "bfcl": (0.07, 0.13)}
KIND_SWEEP = {"vgc_kind_d03": (0.3, 0.9), "vgc_kind_d06": (0.6, 0.9), "vgc_kind_d07": (0.7, 0.9)}
EASYTOOL_LAST = (0.75, 0.5)
KEEPSTRUCT_TAUS = (0.8, 0.5)
SEEDS = (0, 1, 2)
LARGE = ("qwen2.5:14b-instruct-q8_0", "qwen2.5:32b-instruct-q8_0", "llama3.3:70b-instruct-q4_K_M")
RETRIEVAL = [f"{r}{k}" for r in ("bm25top", "dense") for k in (3, 20, 40)]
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


def matched(name, datasets, steps_of, start_of, target_of, tasks, home, tools, tokens):
    """{fp: schema} for one ordered condition, matched per dataset (tools homed in `datasets` only)."""
    steps = {fp: {"schemas": steps_of[fp], "start": start_of(fp)} for fp in steps_of}
    chosen = {}
    for d in datasets:
        uses = {}
        for t in tasks[d]:
            for tool in t.tools:
                fp = ToolSchema(tool).fingerprint()
                uses[fp] = uses.get(fp, 0) + 1
        mine = [fp for fp in uses if home[fp] == d]
        fixed = sum(tokens(d, steps[fp]["schemas"][chosen[fp]]) * n for fp, n in uses.items() if fp not in mine)
        steps["_fixed"] = fixed
        steps["_original"] = sum(tokens(d, tools[fp][0]) * n for fp, n in uses.items())
        target = target_of(d, uses)
        chosen.update(match_dataset(d, mine, uses, steps, target, tokens, random.Random(f"match:{name}:{d}")))
    return {fp: steps[fp]["schemas"][k] for fp, k in chosen.items()}


def build(model, args, atomizer, tools, tasks, home, base_counts, truncator):
    folder = RUNS / "vgc" / slug(model)
    label = tokenizer_label(model)
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
    tokens = Tokens(tokenizer)
    scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
              for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in tools}
    missing = set(tools) - set(scores)
    if missing:
        raise SystemExit(f"{model}: {len(missing)} tools of {args.datasets} are not scored")
    old = shards.load(folder, "compressed_tools_extra")
    vgc = json.loads((folder / "compressed_tools.json").read_text(encoding="utf-8"))
    table, matching, skipped = {}, {}, []
    kinds = lambda s, ks: [a for a in s if a.kind in ks]

    # Exp 7 and Exp 13
    for fp, s in scores.items():
        schema = ToolSchema(tools[fp][0])
        for name, (tau_d, tau_p) in KIND_SWEEP.items():
            chosen = coarsest(deletions_at(s, tau_d, kinds(s, DESCRIPTION_KINDS))
                              + deletions_at(s, tau_p, kinds(s, PARAM_KINDS)))
            table.setdefault(name, {})[fp] = atomizer.delete(schema, chosen).to_dict()
        if home[fp].startswith("rotbench"):
            tau_d, tau_p = KIND_TAUS["vgc_kind_b"]
            chosen = coarsest(deletions_at(s, tau_d, kinds(s, DESCRIPTION_KINDS))
                              + deletions_at(s, tau_p, kinds(s, PARAM_KINDS)) + kinds(s, ("optional_property",)))
            table.setdefault("vgc_kind_b_dropopt", {})[fp] = atomizer.delete(schema, chosen).to_dict()

    # Exp 9, on the EASYTOOL tables (every tool must have one)
    easy = old.get("easytool", {})
    if all(fp in easy for fp in tools):
        for r in EASYTOOL_LAST:
            table[f"easytool_last@{r:g}"] = {fp: map_descriptions(easy[fp], lambda t: truncate(t, r, truncator, "last"))
                                             for fp in tools}
    else:
        skipped.append(f"easytool_last: {sum(fp not in easy for fp in tools)} tools have no easytool table")

    # Exp 6, budget-matched VGC
    thresholds = {k: KIND_TAUS["vgc_kind_b"][0] for k in DESCRIPTION_KINDS}
    thresholds.update({k: KIND_TAUS["vgc_kind_b"][1] for k in PARAM_KINDS})
    orders = {"vgcs_text": {fp: sorted(kinds(s, VGC_TEXT_KINDS), key=lambda a: (-s[a], repr(a.path), a.kind))
                            for fp, s in scores.items()},
              "vgcs_kind_b": {fp: sorted(kinds(s, thresholds), key=lambda a: (thresholds[a.kind] - s[a], repr(a.path),
                                                                               a.kind)) for fp, s in scores.items()}}
    by_saving = {}
    for d, ss in SAVINGS.items():
        if d in args.datasets:
            for v in ss:
                by_saving.setdefault(v, []).append(d)
    for method, order in orders.items():
        steps_of = {fp: ordered_steps(ToolSchema(tools[fp][0]), order[fp], order[fp], atomizer) for fp in scores}
        for s_target, datasets in sorted(by_saving.items()):
            name = f"{method}@{s_target:g}"
            in_scope = {fp for fp in steps_of if home[fp] in datasets}

            def start_of(fp, s_target=s_target):
                d, schemas = home[fp], steps_of[fp]
                want = (1 - s_target) * tokens(d, schemas[0])
                return min(range(len(schemas)), key=lambda k: (abs(tokens(d, schemas[k]) - want), k))

            def target_of(d, uses, s_target=s_target):
                return (1 - s_target) * sum(tokens(d, tools[fp][0]) * n for fp, n in uses.items())

            table[name] = matched(name, datasets, {fp: steps_of[fp] for fp in in_scope}, start_of, target_of, tasks,
                                  home, tools, tokens)

    # Exp 14, random over non-structural atoms at vgc_keepstruct@τ's saving (BFCL)
    if model in LARGE and "bfcl" in args.datasets:
        bfcl_fps = {fp for fp in scores if home[fp] == "bfcl"}
        for tau in KEEPSTRUCT_TAUS:
            ref = old.get(f"vgc_keepstruct@{tau:g}", {})
            if not all(fp in ref for fp in bfcl_fps):
                skipped.append(f"random_ns@{tau:g}: no vgc_keepstruct@{tau:g} table")
                continue
            for seed in SEEDS:
                name = f"random_ns@{tau:g}_s{seed}"
                steps_of, starts = {}, {}
                for fp in bfcl_fps:
                    s = scores[fp]
                    struct = [a for a in s if a.kind in STRUCT_KINDS]
                    eligible = [a for a in s if a.kind not in STRUCT_KINDS
                                and not any(is_within(x.path, a.path) for x in struct)]
                    eligible.sort(key=lambda a: (repr(a.path), a.kind))
                    random.Random(f"ns{seed}:{fp}").shuffle(eligible)
                    steps_of[fp] = ordered_steps(ToolSchema(tools[fp][0]), eligible, eligible, atomizer)
                    want = tokens("bfcl", ref[fp])
                    starts[fp] = min(range(len(steps_of[fp])), key=lambda k: (abs(tokens("bfcl", steps_of[fp][k]) - want), k))
                table[name] = matched(name, ["bfcl"], steps_of, starts.get,
                                      lambda d, uses: sum(tokens(d, ref[fp]) * n for fp, n in uses.items()),
                                      tasks, home, tools, tokens)

    # Token counts, exactly as examples/build_tier1.py counts them
    lookup = {**vgc, **old, **table}
    counts = {}
    for d in args.datasets:
        counts[d] = {}
        names = list(table) + (RETRIEVAL if d == "metatool" else [])
        for condition in names:
            if condition not in RETRIEVAL and any(ToolSchema(tool).fingerprint() not in lookup[condition]
                                                  for t in tasks[d] for tool in t.tools):
                continue
            rows = {}
            for task in tasks[d]:
                view, compressed = task_view(task, condition, lookup)
                system, user = messages(view, compressed)
                rows[task.id] = [len(tokenizer.encode(tool_block(view, compressed))),
                                 len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                 + sum(len(tokenizer.encode(c)) for _, c in task.history)]
            counts[d][condition] = rows

    # Check the matched savings
    for d in args.datasets:
        none = sum(r[0] for r in base_counts[label][d]["none"].values())
        saved = lambda c: 1 - sum(r[0] for r in counts[d][c].values()) / none
        for c in list(counts[d]):
            method, _, rest = c.partition("@")
            if method in ("vgcs_text", "vgcs_kind_b"):
                target = float(rest)
            elif method == "random_ns":
                ref = f"vgc_keepstruct@{rest.partition('_s')[0]}"
                ref_counts = shards.load(folder, "token_counts_extra", depth=2).get(d, {}).get(ref)
                if ref_counts is None:
                    continue
                target = 1 - sum(r[0] for r in ref_counts.values()) / none
            else:
                continue
            got = saved(c)
            matching.setdefault(d, {})[c] = {"target": round(target, 5), "achieved": round(got, 5),
                                             "gap_pp": round(100 * (got - target), 3)}
            if abs(got - target) > TOLERANCE:
                skipped.append(f"{d} {c}: saving {got:.4f}, target {target:.4f} (not reachable)")
                del counts[d][c]
                matching[d][c]["skipped"] = True

    # Append only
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
    path = folder / "next_round_matching.json"
    merged = json.loads(path.read_text()) if path.exists() else {}
    for d, by_name in matching.items():
        merged.setdefault(d, {}).update(by_name)
    write_json(path, merged, indent=2)
    for d, by_name in matching.items():
        worst = max(abs(v["gap_pp"]) for v in by_name.values() if not v.get("skipped"))
        print(f"{model} {d}: {len(by_name)} matched conditions, largest gap {worst:.2f} pp")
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
    for d in args.datasets:
        for t in tasks[d]:
            for tool in t.tools:
                home.setdefault(ToolSchema(tool).fingerprint(), d)
    base_counts = json.loads((ROOT / "data/baselines/token_counts.json").read_text())
    truncator = HFTokenizer(HYPERPARAMETERS.truncation_tokenizer)
    for model in args.models:  # one build per model folder at a time (each writes only its own model's files)
        with (RUNS / "vgc" / slug(model) / ".build.lock.tmp").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            build(model, args, atomizer, tools, tasks, home, base_counts, truncator)
    return 0


if __name__ == "__main__":
    sys.exit(main())
