"""Count schema and prompt tokens for VGC's compressed schemas, as build_baselines.py does for the baselines.

Needs `transformers` (the .venv-baselines environment). Reads runs/vgc/<model>/compressed_tools.json from
examples/score_vgc.py --phase compress and writes runs/vgc/<model>/token_counts.json
({dataset: {condition: {task id: [tool block, full prompt]}}}) with the target model's tokenizer.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.run_baselines import slug, tokenizer_label
from vgc import HYPERPARAMETERS
from vgc.baselines import apply_table
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")  # benchmark files; Exp 26 reads data_heldout
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")  # results root; another setting writes its own (e.g. runs_campuscluster)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS,
                        help="Only these datasets (their tools must all be in compressed_tools.json)")
    args = parser.parse_args(argv)
    folder = RUNS / "vgc" / slug(args.model)
    table = json.loads((folder / "compressed_tools.json").read_text(encoding="utf-8"))
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(args.model)])
    counts = {}
    for dataset in args.datasets:
        counts[dataset] = {}
        for condition in table:
            rows = {}
            for task in load_tasks(dataset, DATA):
                tools = [apply_table(tool, condition, table) for tool in task.tools]
                system, user = messages(task, tools)
                rows[task.id] = [len(tokenizer.encode(tool_block(task, tools))),
                                 len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                       + sum(len(tokenizer.encode(c)) for _, c in task.history)]
            counts[dataset][condition] = rows
    (folder / "token_counts.json").write_text(json.dumps(counts) + "\n")
    print(f"Wrote {folder / 'token_counts.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
