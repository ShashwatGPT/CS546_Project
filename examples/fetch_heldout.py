"""Exp 26 (AnalysisVGC 10.3): the held-out catalogue. BFCL v3's `live_simple` and `live_multiple` categories: tasks and
function schemas contributed by users of the leaderboard (real APIs), disjoint from the `simple` and `multiple`
categories every other experiment uses, at the same pinned revision and in the same format, so the BFCL loader, prompt
and argument scorer apply unchanged. No tuning is done on it.

Writes data_heldout/bfcl/sample_600.json (every live_simple item, and a seeded sample of live_multiple up to 600 in
all), provenance.json and LICENSE. data_heldout/ is read in place of data/ when VGC_DATA_ROOT=data_heldout; data/ is
not touched. Standard library only.

    python3 examples/fetch_heldout.py
"""
from __future__ import annotations

from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.fetch_benchmarks import BFCL, BFCL_LICENSE, BFCL_REV, fetch, jsonl, sha, write

ROOT = Path(__file__).resolve().parent.parent
TOTAL, SEED = 600, 0


def main(argv=None):
    folder = ROOT / "data_heldout/bfcl"
    folder.mkdir(parents=True, exist_ok=True)
    items, sources = [], {}
    for category in ("live_simple", "live_multiple"):
        questions_raw = fetch(f"{BFCL}/BFCL_v3_{category}.json")
        answers_raw = fetch(f"{BFCL}/possible_answer/BFCL_v3_{category}.json")
        answers = {a["id"]: a["ground_truth"] for a in jsonl(answers_raw)}
        questions = jsonl(questions_raw)
        n = min(len(questions), TOTAL - len(items))
        for q in sorted(random.Random(SEED).sample(questions, n), key=lambda q: questions.index(q)):
            items.append({"id": q["id"], "category": category, "question": q["question"],
                          "function": q["function"], "ground_truth": answers[q["id"]]})
        sources[category] = {"questions_sha256": sha(questions_raw), "answers_sha256": sha(answers_raw),
                             "source_items": len(questions), "sampled": n}
    digest = write(folder, f"sample_{TOTAL}.json", items)
    (folder / "LICENSE").write_bytes(fetch(BFCL_LICENSE))
    write(folder, "provenance.json", {
        "dataset": "BFCL v3 live (held-out catalogue, Exp 26)", "revision": BFCL_REV, "source_url": BFCL,
        "sources": sources, "seed": SEED,
        "sampling": "every live_simple item; random.Random(seed).sample of live_multiple up to 600 items in all, in file order",
        "sample_sha256": digest, "license": "Apache-2.0 (gorilla repository LICENSE)"})
    print(f"{len(items)} items, {sources}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
