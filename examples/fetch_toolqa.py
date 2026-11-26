"""Freeze the inputs of the ToolQA experiment (docs/toolqa_plan.md) under data_toolqa/, before any scoring.

    data_toolqa/toolqa/tools.json            the 13 ToolQA tools as JSON function schemas (examples/toolqa_tools.py)
    data_toolqa/toolqa/questions_easy.jsonl  ToolQA's 800 easy questions (id, domain, question, answer)
    data_toolqa/toolqa/pilot.json            80 question ids, 10 per domain (seeded)
    data_toolqa/toolqa/distractors.json      12 BFCL functions (seeded, from data/bfcl) that catalogue B adds
    data_toolqa/bfcl/sample_600.json         one BFCL-format item holding the 13 tools, so that examples/score_vgc.py
                                             scores their atoms with VGC_DATA_ROOT=data_toolqa
    data_toolqa/toolqa/provenance.json, LICENSE

Catalogue A is the 13 tools; catalogue B is the 13 tools and the 12 distractors. The plan asked for 87 distractors
(100 tools); 100 schemas are about 16,000 tokens, which does not fit the 8,192-token context every run uses, so B has
25 tools (about 4,000 tokens). Reads $TOOLQA_HOME/ToolQA (the cloned repository). Standard library only.

    python3 examples/fetch_toolqa.py
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.toolqa_tools import HOME, NAMES, TOOLS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data_toolqa"
DOMAINS = ("flight", "coffee", "agenda", "yelp", "dblp", "scirex", "gsm8k", "airbnb")
SEED, PILOT_PER_DOMAIN, DISTRACTORS = 0, 10, 12


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main(argv=None):
    repo = HOME / "ToolQA"
    revision = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    questions, pilot = [], []
    for domain in DOMAINS:
        with (repo / f"data/questions/easy/{domain}-easy.jsonl").open(encoding="utf-8") as stream:
            rows = [json.loads(line) for line in stream if line.strip()]
        rows = [{"id": r["qid"], "domain": domain, "question": r["question"], "answer": str(r["answer"])} for r in rows]
        questions += rows
        pilot += sorted(random.Random(f"{SEED}:{domain}").sample([r["id"] for r in rows], PILOT_PER_DOMAIN))
    folder = OUT / "toolqa"
    folder.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(q, ensure_ascii=False) + "\n" for q in questions)
    (folder / "questions_easy.jsonl").write_text(text, encoding="utf-8")
    seen, pool = set(), []
    for item in json.loads((ROOT / "data/bfcl/sample_600.json").read_text(encoding="utf-8")):
        for tool in item["function"]:
            key = json.dumps(tool, sort_keys=True)
            if key not in seen and tool["name"] not in NAMES:
                seen.add(key)
                pool.append(tool)
    distractors = random.Random(f"{SEED}:distractors").sample(pool, DISTRACTORS)
    sample = [{"id": "toolqa_tools", "category": "toolqa", "function": TOOLS, "ground_truth": [],
               "question": [[{"role": "user", "content": "(the ToolQA tool catalogue; scored, never asked)"}]]}]
    digests = {"tools": write(folder / "tools.json", TOOLS), "pilot": write(folder / "pilot.json", pilot),
               "distractors": write(folder / "distractors.json", distractors),
               "bfcl_item": write(OUT / "bfcl/sample_600.json", sample),
               "questions": hashlib.sha256(text.encode("utf-8")).hexdigest()}
    (folder / "LICENSE").write_bytes((repo / "LICENSE").read_bytes())
    write(folder / "provenance.json", {
        "dataset": "ToolQA easy questions", "source_url": "https://github.com/night-chen/ToolQA", "revision": revision,
        "questions": len(questions), "domains": list(DOMAINS), "pilot_per_domain": PILOT_PER_DOMAIN, "seed": SEED,
        "pilot_sampling": "sorted(random.Random(f'{seed}:{domain}').sample(ids, 10)) per domain",
        "distractor_sampling": "random.Random(f'{seed}:distractors').sample(unique tools of data/bfcl/sample_600.json, 12)",
        "tools": "13 JSON function schemas written from ToolQA's tool documentation (examples/toolqa_tools.py)",
        "sha256": digests, "license": "Apache-2.0 (ToolQA repository LICENSE)"})
    print(f"{len(questions)} questions, {len(pilot)} pilot ids, {len(distractors)} distractors: "
          f"{[t['name'] for t in distractors]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
