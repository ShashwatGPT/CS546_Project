"""Add RoTBench's noisy levels (slight, medium, heavy, union; first and third turn) as the dataset rotbench_noisy.

User decision, 2026-10-26 (see runs/README.md). Writes data/rotbench/noisy/<turn>_turn_<level>.json from the pinned
revision, every item of each file, and records them in data/rotbench/provenance.json. Slight, medium and heavy hold two
noisy copies of each Clean item, union one: 735 first-turn and 490 third-turn tasks. Truncation and LLMLingua-2 run
only on descriptions not yet compressed, and token counts are added for the new ids (examples/extend_bfcl.py:
extend_baseline_tables). Needs `transformers` and `llmlingua` (.venv-baselines). Afterwards: examples/score_vgc.py
(regenerate, judge, compress) and examples/build_vgc.py per model, then examples/run_baselines.py --datasets
rotbench_noisy and examples/run_peakedness.py.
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
from vgc.benchmarks import ROTBENCH_NOISY_FILES, load_tasks

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="mps")
    args = parser.parse_args(argv)
    folder = ROOT / "data/rotbench"
    provenance = json.loads((folder / "provenance.json").read_text())
    noisy = provenance.setdefault("noisy", {})
    for name in ROTBENCH_NOISY_FILES:
        turn, _, level = Path(name).stem.split("_")
        url = f"{ROTBENCH}/Data/{turn.title()}_Turn/{level}.json"
        raw = fetch(url)
        items = json.loads(raw)
        digest = write(folder / "noisy", Path(name).name, items)
        noisy[name] = {"source_url": url, "source_sha256": sha(raw), "items": len(items),
                       "sampling": f"all {level.title()} {turn}-turn items", "sample_sha256": digest}
        print(f"{name}: {len(items)} items", flush=True)
    write(folder, "provenance.json", provenance)
    tasks = load_tasks("rotbench_noisy", ROOT / "data")
    print(f"{len(tasks)} noisy RoTBench tasks", flush=True)
    extend_baseline_tables("rotbench_noisy", tasks, args.device)
    return 0


if __name__ == "__main__":
    sys.exit(main())
