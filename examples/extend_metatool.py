"""Grow the MetaTool sample from 300 to 1000 queries without changing the 300 already evaluated.

The 300 queries stay as they are; 700 more are drawn (seed 1) from the remaining source rows whose tool is in the
catalog. Writes data/metatool/queries_1000.json and records the rule in provenance.json. Token counts for the new task
ids are added to data/baselines/token_counts.json from the committed compressed_text.json, so LLMLingua-2 is not rerun
and the existing counts are left unchanged (the script checks this). Needs `transformers` (.venv-baselines).
Run examples/build_vgc.py for each model afterwards for the vgc@τ counts.
"""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.fetch_benchmarks import METATOOL, fetch, sha, write
from vgc import HYPERPARAMETERS
from vgc.baselines import apply_table, conditions
from vgc.benchmarks import load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
EXTRA, SEED = 700, 1


def main() -> int:
    folder = ROOT / "data/metatool"
    provenance = json.loads((folder / "provenance.json").read_text())
    queries_raw = fetch(provenance["queries"]["source_url"])
    if sha(queries_raw) != provenance["queries"]["source_sha256"]:
        raise SystemExit("MetaTool source CSV changed since the 300-query sample was drawn")
    catalog = json.loads((folder / "plugin_des.json").read_text())
    rows = [r for r in csv.DictReader(io.StringIO(queries_raw.decode("utf-8"))) if r["Tool"] in catalog]
    old = json.loads((folder / "queries_300.json").read_text())
    used = {int(q["id"].split("_")[1]) for q in old}
    for q in old:  # the ids index the same filtered rows
        i = int(q["id"].split("_")[1])
        assert rows[i]["Query"] == q["query"] and rows[i]["Tool"] == q["tool"], q["id"]
    remaining = [i for i in range(len(rows)) if i not in used]
    picked = sorted(used | set(random.Random(SEED).sample(remaining, EXTRA)))
    sample = [{"id": f"metatool_{i}", "query": rows[i]["Query"], "tool": rows[i]["Tool"]} for i in picked]
    digest = write(folder, f"queries_{len(sample)}.json", sample)
    provenance["queries_extended"] = {
        "file": f"queries_{len(sample)}.json", "sample": len(sample), "base": "queries_300.json", "extra": EXTRA,
        "seed": SEED, "sampling": "queries_300 plus sorted(random.Random(1).sample(rows not in queries_300, 700))",
        "sample_sha256": digest}
    write(folder, "provenance.json", provenance)

    tasks = load_tasks("metatool", ROOT / "data")
    assert len(tasks) == len(sample), "point vgc/benchmarks.py METATOOL_QUERIES at the new file first"
    table = json.loads((ROOT / "data/baselines/compressed_text.json").read_text(encoding="utf-8"))
    path = ROOT / "data/baselines/token_counts.json"
    counts = json.loads(path.read_text())
    for label, name in HYPERPARAMETERS.count_tokenizers:
        tokenizer = HFTokenizer(name)
        for condition in conditions():
            rows_out = counts[label]["metatool"][condition]
            tools = [apply_table(tool, condition, table) for tool in tasks[0].tools]  # one catalog for every query
            block = len(tokenizer.encode(tool_block(tasks[0], tools)))
            for task in tasks:
                system, user = messages(task, tools)
                row = [block, len(tokenizer.encode(system)) + len(tokenizer.encode(user))]
                if task.id in rows_out and rows_out[task.id] != row:
                    raise SystemExit(f"{label}/{condition}/{task.id}: recomputed count {row} != stored {rows_out[task.id]}")
                rows_out[task.id] = row
        print(f"{label}: counts for {len(tasks)} MetaTool tasks", flush=True)
    path.write_text(json.dumps(counts) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
