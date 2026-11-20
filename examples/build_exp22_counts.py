"""Exp 22 (AnalysisVGC 10.3) token counts: `<retriever><k>_vgc_kind_b` on MetaTool, retriever in {bm25top, dense},
k in {3, 5, 10, 20}. The schemas are per-task views of the stored vgc_kind_b table (examples/run_baselines.py
task_view), so nothing is added to a schema table; only runs/vgc/<model>/token_counts_extra*.json grows (vgc/shards.py),
under the per-model build lock. Counts already there must come out unchanged. No model calls.

    .venv-baselines/bin/python examples/build_exp22_counts.py --models qwen2.5:7b-instruct-q8_0 ...
"""
from __future__ import annotations

import argparse
import fcntl
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.run_baselines import slug, task_view, tokenizer_label
from vgc import HYPERPARAMETERS, ToolSchema, shards
from vgc.benchmarks import load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
INNER = "vgc_kind_b"
CONDITIONS = tuple(f"{r}{k}_{INNER}" for r in ("bm25top", "dense") for k in (3, 5, 10, 20))


def build(model, tasks, dry_run):
    folder = RUNS / "vgc" / slug(model)
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(model)])
    lookup = {INNER: shards.load(folder, "compressed_tools_extra")[INNER]}
    lacking = {ToolSchema(tool).fingerprint() for t in tasks for tool in t.tools} - set(lookup[INNER])
    if lacking:
        raise SystemExit(f"{model}: {INNER} lacks {len(lacking)} MetaTool tools")
    counts = shards.load(folder, "token_counts_extra", depth=2)
    seen = {}
    size = lambda text: seen.setdefault(text, len(tokenizer.encode(text)))
    for condition in CONDITIONS:
        rows = {}
        for task in tasks:
            view, compressed = task_view(task, condition, lookup)
            system, user = messages(view, compressed)
            rows[task.id] = [size(tool_block(view, compressed)),
                             size(system) + size(user) + sum(size(c) for _, c in task.history)]
        old = counts.setdefault("metatool", {}).setdefault(condition, rows)
        if old != rows:
            raise SystemExit(f"{model}: token counts of metatool/{condition} would change")
        print(f"{model} {condition}: {sum(r[0] for r in rows.values()) / len(rows):.1f} schema tokens per prompt", flush=True)
    if not dry_run:
        shards.write(folder, "token_counts_extra", counts, depth=2)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--dry-run", action="store_true", help="print the sizes, write nothing")
    args = parser.parse_args(argv)
    tasks = load_tasks("metatool", ROOT / "data")
    for model in args.models:
        with (RUNS / "vgc" / slug(model) / ".build.lock.tmp").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            build(model, tasks, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
