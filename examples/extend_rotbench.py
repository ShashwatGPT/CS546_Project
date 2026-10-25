"""Add RoTBench's 70 Clean third-turn tasks to the 105 first-turn tasks (user decision, 2026-10-25; see runs/README.md).

Writes data/rotbench/third_turn_clean.json from the pinned revision and records it in provenance.json. Each task acts
after two earlier steps, which vgc/benchmarks.py passes as history. Truncation and LLMLingua-2 run only on descriptions
not yet compressed, and token counts are added for the new ids (examples/extend_bfcl.py: extend_baseline_tables).
Needs `transformers` and `llmlingua` (.venv-baselines). Afterwards: examples/score_vgc.py (regenerate, judge, compress)
and examples/build_vgc.py per model, then examples/run_peakedness.py and examples/run_baselines.py --datasets rotbench.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.extend_bfcl import extend_baseline_tables
from examples.fetch_benchmarks import ROTBENCH, fetch, sha, write
from vgc.benchmarks import ROTBENCH_FILES, load_tasks

ROOT = Path(__file__).resolve().parent.parent
FILE = "third_turn_clean.json"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="mps")
    args = parser.parse_args(argv)
    if FILE not in ROTBENCH_FILES:
        raise SystemExit(f"add {FILE} to ROTBENCH_FILES in vgc/benchmarks.py first")
    folder = ROOT / "data/rotbench"
    url = f"{ROTBENCH}/Data/Third_Turn/clean.json"
    raw = fetch(url)
    items = json.loads(raw)
    digest = write(folder, FILE, items)
    provenance = json.loads((folder / "provenance.json").read_text())
    provenance["third_turn"] = {"source_url": url, "source_sha256": sha(raw), "items": len(items), "file": FILE,
                                "sampling": "all Clean third-turn items", "sample_sha256": digest,
                                "history": "turns between the query and the answer; function results as tool messages"}
    write(folder, "provenance.json", provenance)
    tasks = load_tasks("rotbench", ROOT / "data")
    print(f"{len(tasks)} RoTBench tasks ({len(items)} third-turn)", flush=True)
    extend_baseline_tables("rotbench", tasks, args.device)
    return 0


if __name__ == "__main__":
    sys.exit(main())
