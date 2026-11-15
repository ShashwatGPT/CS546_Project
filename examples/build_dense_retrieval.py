"""E22 (TODOs.md 3b): a dense retriever for MetaTool, next to BM25, behind `dense<k>` and `dense<k>_<condition>`.

BAAI/bge-small-en-v1.5 (revision pinned in environment.lock.campuscluster.json) embeds each tool as "name: description"
and each query with BGE's retrieval instruction; CLS pooling, L2-normalised, cosine similarity (BGE's recipe). The 10
best tools per MetaTool task are written, best first, to runs/text_baselines/dense_retrieval.json, which
examples/run_baselines.py reads (the runs themselves need no torch). Recall@k of the gold tool is printed and stored for
the dense retriever and for BM25 (examples/score_contrast.py). Needs torch and transformers (.venv-baselines).

    .venv-baselines/bin/python examples/build_dense_retrieval.py
    .venv-baselines/bin/python examples/build_dense_retrieval.py --depth 40 --out runs/text_baselines/dense_retrieval_40.json
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_contrast import BM25, query_words
from vgc.benchmarks import load_tasks

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
MODEL = "BAAI/bge-small-en-v1.5"
INSTRUCTION = "Represent this sentence for searching relevant passages: "
DEPTH = 10


def embed(texts, tokenizer, model, device, batch=64):
    import torch
    out = []
    with torch.no_grad():
        for i in range(0, len(texts), batch):
            inputs = tokenizer(texts[i:i + batch], padding=True, truncation=True, max_length=512,
                               return_tensors="pt").to(device)
            cls = model(**inputs).last_hidden_state[:, 0]
            out.append(torch.nn.functional.normalize(cls.float(), dim=-1).cpu())
    return torch.cat(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=RUNS / "text_baselines/dense_retrieval.json")
    parser.add_argument("--depth", type=int, default=DEPTH,
                        help="tools kept per task; Exp 10 (2026-11-15) writes 40 to dense_retrieval_40.json")
    args = parser.parse_args(argv)
    import torch
    from transformers import AutoModel, AutoTokenizer
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL).to(device).eval()
    tasks = load_tasks("metatool", ROOT / "data")
    tools = list(tasks[0].tools)
    assert all([t["name"] for t in task.tools] == [t["name"] for t in tools] for task in tasks)
    docs = embed([f"{t['name']}: {t.get('description', '')}" for t in tools], tokenizer, model, device)
    queries = embed([INSTRUCTION + task.query for task in tasks], tokenizer, model, device)
    similarity = queries @ docs.T
    ranking = {task.id: [tools[j]["name"] for j in similarity[i].argsort(descending=True)[:args.depth].tolist()]
               for i, task in enumerate(tasks)}
    bm25 = BM25(tools)
    recall = {}
    for k in [k for k in (3, 5, 10, 20, 40) if k <= args.depth]:
        recall[f"dense@{k}"] = sum(task.gold in ranking[task.id][:k] for task in tasks) / len(tasks)
        recall[f"bm25@{k}"] = sum(task.gold in bm25.rank(query_words(task.query))[:k] for task in tasks) / len(tasks)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"model": MODEL, "device": device, "pooling": "CLS, L2-normalised",
                                    "document": "name: description", "query_instruction": INSTRUCTION,
                                    "recall": {k: round(v, 4) for k, v in recall.items()}, "ranking": ranking},
                                   indent=1) + "\n")
    print(f"dense retrieval for {len(tasks)} MetaTool tasks on {device}; recall {recall}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
