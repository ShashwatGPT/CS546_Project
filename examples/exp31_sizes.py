"""Exp 31 (RQ2, no model calls): absolute schema size under every condition, per prompt and per tool.

For each target model (its tokenizer), dataset and condition with stored token counts:

    schema_tokens_per_prompt   mean tool-block tokens per task prompt (the stored counts the runs report)
    prompt_tokens              mean full-prompt tokens
    saved                      1 - sum(tool block) / sum(vanilla tool block)
    tool_tokens_mean/_median   tokens of one tool as the dataset's prompt renders it, over the dataset's unique tools
    none_tokens_mean/_median   the same for the vanilla schema
    larger_n, larger_share     unique tools whose schema has MORE tokens than vanilla
    larger_mean_added, larger_max_added   tokens added, over the tools that grew
    smaller_n, equal_n         the other tools

Per-tool columns are empty for conditions that change the task rather than each schema (opaque names, retrieval,
hist_*: per-task views) and where a table does not hold every tool of the dataset. A tool that appears in several
tasks counts once. Conditions come from the same tables examples/run_baselines.py reads.

    .venv-baselines/bin/python examples/exp31_sizes.py  ->  runs/analysis/exp31_sizes.csv, exp31_sizes.md
"""
from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
from statistics import fmean, median
import sys
from types import SimpleNamespace

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.e18_paired import write
from examples.e21_deleted_by_kind import MODELS, RUNS
from examples.run_baselines import ROOT, slug, tokenizer_label
from examples.score_vgc import unique_tools
from vgc import HYPERPARAMETERS, shards, stats
from vgc.baselines import HIST_METHODS, VIEW_METHODS, apply_table, parse_condition
from vgc.benchmarks import DATASETS, tool_block

FIELDS = ["model", "dataset", "condition", "tasks", "schema_tokens_per_prompt", "prompt_tokens", "saved", "tools",
          "tool_tokens_mean", "tool_tokens_median", "none_tokens_mean", "none_tokens_median", "larger_n",
          "larger_share", "larger_mean_added", "larger_max_added", "smaller_n", "equal_n"]
FOCUS = ("easytool", "easytool_last@0.75", "easytool_last@0.5")


def tables(model):
    """(table, counts) for `model`, merged as examples/run_baselines.py merges them."""
    base, extra, folder = ROOT / "data/baselines", RUNS / "text_baselines", RUNS / "vgc" / slug(model)
    label = tokenizer_label(model)
    table = json.loads((base / "compressed_text.json").read_text(encoding="utf-8"))
    counts = json.loads((base / "token_counts.json").read_text())[label]
    table.update(json.loads((extra / "compressed_text_extra.json").read_text(encoding="utf-8")))
    for dataset, by_condition in json.loads((extra / "token_counts_extra.json").read_text())[label].items():
        counts.setdefault(dataset, {}).update(by_condition)
    table.update(json.loads((folder / "compressed_tools.json").read_text(encoding="utf-8")))
    for dataset, by_condition in json.loads((folder / "token_counts.json").read_text()).items():
        counts.setdefault(dataset, {}).update(by_condition)
    table.update(shards.load(folder, "compressed_tools_extra"))
    for dataset, by_condition in shards.load(folder, "token_counts_extra", depth=2).items():
        counts.setdefault(dataset, {}).update(by_condition)
    return table, counts


def analyse(model, tools, tokenizers, cache):
    label = tokenizer_label(model)
    if label not in tokenizers:
        tokenizers[label] = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
    seen = cache.setdefault(label, {})

    def size(text):
        if text not in seen:
            seen[text] = len(tokenizers[label].encode(text))
        return seen[text]

    table, counts = tables(model)
    rows = []
    for dataset in DATASETS:
        if "none" not in counts.get(dataset, {}):
            continue
        stub = SimpleNamespace(dataset=dataset)
        mine = [tool for tool, where in tools.values() if dataset in where]
        vanilla = [size(tool_block(stub, [tool])) for tool in mine]
        none_total = sum(r[0] for r in counts[dataset]["none"].values())
        for condition, per_task in counts[dataset].items():
            row = {"model": slug(model), "dataset": dataset, "condition": condition, "tasks": len(per_task),
                   "schema_tokens_per_prompt": fmean(r[0] for r in per_task.values()),
                   "prompt_tokens": fmean(r[1] for r in per_task.values()),
                   # a retrieval or partly run condition covers other prompts than `none`: compare the same tasks
                   "saved": 1 - sum(r[0] for r in per_task.values())
                   / (sum(counts[dataset]["none"][t][0] for t in per_task) if set(per_task) <= set(counts[dataset]["none"])
                      else none_total)}
            try:
                per_tool = parse_condition(condition)[0] not in VIEW_METHODS + HIST_METHODS
                sizes = [size(tool_block(stub, [apply_table(tool, condition, table)])) for tool in mine] if per_tool else None
            except (KeyError, ValueError):
                sizes = None  # the table lacks some tool of this dataset
            if sizes:
                added = [s - v for s, v in zip(sizes, vanilla) if s > v]
                row.update({"tools": len(mine), "tool_tokens_mean": fmean(sizes), "tool_tokens_median": float(median(sizes)),
                            "none_tokens_mean": fmean(vanilla), "none_tokens_median": float(median(vanilla)),
                            "larger_n": len(added), "larger_share": len(added) / len(mine),
                            "larger_mean_added": fmean(added) if added else 0.0,
                            "larger_max_added": max(added, default=0),
                            "smaller_n": sum(s < v for s, v in zip(sizes, vanilla)),
                            "equal_n": sum(s == v for s, v in zip(sizes, vanilla))})
            rows.append(row)
    return rows


def main(argv=None):
    tools, tokenizers, cache, rows = unique_tools(DATASETS), {}, {}, []
    for model in MODELS:
        found = analyse(model, tools, tokenizers, cache)
        rows += found
        print(f"{model}: {len(found)} rows, {sum('tools' in r for r in found)} with per-tool sizes", flush=True)
    out = RUNS / "analysis"
    write(rows, FIELDS, out / "exp31_sizes.csv")
    pick = lambda r, keys: {k: r.get(k, "") for k in keys}
    focus = [pick(r, ["model", "dataset", "condition", "saved", "schema_tokens_per_prompt", "tool_tokens_mean",
                      "none_tokens_mean", "tool_tokens_median", "none_tokens_median", "tools", "larger_n",
                      "larger_share", "larger_mean_added", "larger_max_added"])
             for r in rows if r["condition"] in FOCUS and "tools" in r]
    by_condition = defaultdict(list)
    for r in rows:
        if "tools" in r:
            by_condition[r["condition"]].append(r)
    growth = [{"condition": c, "cells": len(rs), "cells_with_growth": sum(r["larger_n"] > 0 for r in rs),
               "tools_larger": sum(r["larger_n"] for r in rs), "tools": sum(r["tools"] for r in rs),
               "larger_share": sum(r["larger_n"] for r in rs) / sum(r["tools"] for r in rs),
               "max_cell_share": max(r["larger_share"] for r in rs), "max_added_tokens": max(r["larger_max_added"] for r in rs),
               "mean_saved": fmean(r["saved"] for r in rs)}
              for c, rs in by_condition.items()]
    grown = sorted((g for g in growth if g["tools_larger"]), key=lambda g: -g["larger_share"])
    clean = sorted(g["condition"] for g in growth if not g["tools_larger"])
    text = ["# Exp 31 (RQ2): absolute schema size per condition", "",
            "Per model (its tokenizer), dataset and condition: tokens per prompt, tokens per tool (unique tools, each "
            "rendered as its dataset's prompt renders it) and how many tools have a LARGER schema than vanilla. All "
            "rows: exp31_sizes.csv. No model calls.", "",
            "## EASYTOOL and EASYTOOL + last-k, every model and dataset", "", stats.to_markdown(focus), "",
            "## Conditions under which some tool grows (summed over models and datasets; a cell is one model x dataset)",
            "", stats.to_markdown(grown) if grown else "(none)", "",
            "## Conditions under which no tool grows", "", ", ".join(clean) or "(none)", ""]
    (out / "exp31_sizes.md").write_text("\n".join(text), encoding="utf-8")
    print(f"Wrote {out / 'exp31_sizes.csv'} and .md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
