"""VGC-CEE (rule-only) tables: components 3 and 4 as rules on top of vgc_kind_b (AnalysisVGC 10.2, Exp 18-19; no
model calls and no new verifier scores).

    vgc_kind_b_slimopt  Exp 18, "slim": vgc_kind_b's deletions, plus the description of every optional property
                        (its name, type, enum and default stay). Deleting an optional_property atom leaves the bare
                        property (name and type; vgc/tool_atomizer.py), so on RoTBench, which has no enums or
                        defaults, this is Exp 13's vgc_kind_b_dropopt; it differs on BFCL.
    vgc_kind_b_rmopt    Exp 18, "drop all": vgc_kind_b's deletions, and every optional property is removed from the
                        schema, name and type included (no atom does that; drop_optional_property keeps both).
    vgc_kind_b_fmt      Exp 19, format-span protection: vgc_kind_b, except that text holding a format span is never
                        deleted. A deleted description with such a span loses only its sentences without one (when it
                        has sentence atoms; otherwise it is kept whole).
    vgc_kind_b_short    Exp 19, shorten-not-delete (rule-only, no behavioural re-check): vgc_kind_b_fmt, and a
                        description that FAILS vgc_kind_b's gate and has three or more sentences keeps only its
                        sentences with a format span and its last sentence.

A format span (FORMAT) is an example ("e.g.", "for example", "such as", "like '...'"), a quoted or back-quoted
literal, a number, a date / time / ID pattern word (format, YYYY, ISO, UTC, id, code, ...) or a unit word.

Appends to runs/vgc/<model>/compressed_tools_extra*.json and token_counts_extra*.json (vgc/shards.py) under the
per-model build lock; entries already there must come out unchanged. Savings per dataset go to
runs/vgc/<model>/rule_only_savings.json. Needs transformers (.venv-baselines).

    .venv-baselines/bin/python examples/build_rule_only.py --models qwen2.5:7b-instruct-q8_0 ...
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.build_tier1 import DESCRIPTION_KINDS, KIND_TAUS, PARAM_KINDS, changed_entries, write_json
from examples.e21_deleted_by_kind import value_at
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at, shards
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block
from vgc.core import coarsest, is_within

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")  # benchmark files; Exp 26 reads data_heldout
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
CONDITIONS = ("vgc_kind_b_slimopt", "vgc_kind_b_rmopt", "vgc_kind_b_fmt", "vgc_kind_b_short")
RULE_DATASETS = ("bfcl", "rotbench", "rotbench_noisy")  # MetaTool schemas have no parameters and few format spans
LONG = 3  # sentences
FORMAT = re.compile(
    r"e\.g\.|i\.e\.|for example|for instance|such as|example:|['\"`][^'\"`]{1,40}['\"`]|\d"
    r"|\b(format|formatted|yyyy|mm|dd|hh|iso|utc|timestamp|regex|pattern|id|ids|identifier|code|codes|url|uri|uuid"
    r"|comma[- ]separated|case[- ]sensitive|lowercase|uppercase|unit|units|percent|percentage|degrees|celsius"
    r"|fahrenheit|meters|metres|miles|km|kg|seconds|minutes|hours|days|usd|currency)\b", re.IGNORECASE)


def has_format(tool, atom):
    value = value_at(tool, atom)
    return isinstance(value, str) and bool(FORMAT.search(value))


def rule_deletions(tool, scores):
    """{condition: atoms to delete} for one tool from its stored scores."""
    atoms = list(scores)
    kinds = lambda ks: [a for a in atoms if a.kind in ks]
    tau_d, tau_p = KIND_TAUS["vgc_kind_b"]
    base = coarsest(deletions_at(scores, tau_d, kinds(DESCRIPTION_KINDS)) + deletions_at(scores, tau_p, kinds(PARAM_KINDS)))
    sentences = lambda a: [c for c in atoms if c.parent == a.path and c.span]

    # Exp 18 slim: the whole description of every optional property
    optional = kinds(("optional_property",))
    slim = [a for a in kinds(("param_description",)) if any(is_within(a.path, o.path) for o in optional)]

    # Exp 19 format protection
    fmt = []
    for a in base:
        if not has_format(tool, a):
            fmt.append(a)
        elif not a.span:
            fmt += [c for c in sentences(a) if not has_format(tool, c)]

    # Exp 19 shorten: descriptions vgc_kind_b keeps whole, with LONG or more sentences
    short = list(fmt)
    gone = lambda a, chosen: any(a == d or is_within(a.path, d.path) or d.parent == a.path for d in chosen)
    for a in kinds(("description", "param_description")):
        parts = sorted(sentences(a), key=lambda c: c.span)
        if len(parts) >= LONG and not gone(a, base):
            short += [c for c in parts[:-1] if not has_format(tool, c)]
    unique = lambda chosen: coarsest(dict.fromkeys(chosen))
    return ({"vgc_kind_b_slimopt": unique(base + slim), "vgc_kind_b_rmopt": unique(base + optional),
             "vgc_kind_b_fmt": unique(fmt), "vgc_kind_b_short": unique(short), "vgc_kind_b": base}, optional)


def without(data, paths):
    """`data` with the properties at `paths` removed (deepest first, so a nested optional property goes with its
    parent or before it)."""
    for path in sorted(paths, key=len, reverse=True):
        holder = data
        try:
            for key in path[:-1]:
                holder = holder[key]
        except (KeyError, IndexError, TypeError):
            continue
        if isinstance(holder, dict):
            holder.pop(path[-1], None)
    return data


def build(model, args, atomizer, tools, tasks, base_counts):
    folder = RUNS / "vgc" / slug(model)
    label = tokenizer_label(model)
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
    scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
              for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in tools}
    missing = set(tools) - set(scores)
    if missing:
        raise SystemExit(f"{model}: {len(missing)} tools of {args.datasets} are not scored")
    old = shards.load(folder, "compressed_tools_extra")
    conditions = CONDITIONS + (("vgc_kind_b",) if args.with_base else ())
    table = {c: {} for c in conditions}
    for fp, s in scores.items():
        schema = ToolSchema(tools[fp][0])
        deletions, optional = rule_deletions(tools[fp][0], s)
        for c, chosen in deletions.items():
            if c not in table:
                continue
            table[c][fp] = atomizer.delete(schema, chosen).to_dict()
        table["vgc_kind_b_rmopt"][fp] = without(table["vgc_kind_b_rmopt"][fp], [a.path for a in optional])

    counts, savings = {}, {}
    for d in args.datasets:
        counts[d] = {}
        none = sum(r[0] for r in base_counts[label][d]["none"].values())
        for condition in conditions:
            rows = {}
            for task in tasks[d]:
                compressed = [table[condition][ToolSchema(t).fingerprint()] for t in task.tools]
                system, user = messages(task, compressed)
                rows[task.id] = [len(tokenizer.encode(tool_block(task, compressed))),
                                 len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                 + sum(len(tokenizer.encode(c)) for _, c in task.history)]
            counts[d][condition] = rows
            savings.setdefault(d, {})[condition] = round(1 - sum(r[0] for r in rows.values()) / none, 5)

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
    if not args.dry_run:
        shards.write(folder, "compressed_tools_extra", table, ensure_ascii=False)
        shards.write(folder, "token_counts_extra", counts, depth=2)
        write_json(folder / "rule_only_savings.json", savings, indent=2)
    for d, by_condition in savings.items():
        print(f"{model} {d}: " + ", ".join(f"{c} {100 * v:.2f}%" for c, v in by_condition.items()), flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--datasets", nargs="+", default=list(RULE_DATASETS), choices=DATASETS)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--with-base", action="store_true",
                        help="also write vgc_kind_b itself (Exp 26: a catalogue examples/build_tier1.py has not built)")
    parser.add_argument("--dry-run", action="store_true", help="print the savings, write nothing")
    args = parser.parse_args(argv)
    atomizer = ToolSchemaAtomizer()
    tools = unique_tools(args.datasets)
    tasks = {d: load_tasks(d, DATA) for d in args.datasets}
    base_counts = json.loads((DATA / "baselines/token_counts.json").read_text())
    for model in args.models:  # one build per model folder at a time (each writes only its own model's files)
        with (RUNS / "vgc" / slug(model) / ".build.lock.tmp").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            build(model, args, atomizer, tools, tasks, base_counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
