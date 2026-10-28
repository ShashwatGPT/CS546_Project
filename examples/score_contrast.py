"""E13 (TODOs.md 3b): a contrastive verifier for VGC on MetaTool, behind the condition `vgc_contrast@τ`.

An atom may be deleted only if the target model still picks the right tool without it, among the tool and its 5 most
similar MetaTool tools (BM25 over name and description). For each tool, up to --queries of its MetaTool queries are
asked with the tool's schema missing that one atom and the 5 neighbours intact (the candidates in a seeded order, the
MetaTool prompt, greedy decoding). The atom passes when every query is answered correctly; a query the model gets wrong
even with the full schema makes the test uninformative, so the atom then fails (is kept). Only atoms that VGC could
delete at the lowest τ of the grid are tested. One tool per line in runs/vgc/<model>/contrast.jsonl; finished tools are
skipped. examples/build_tier1.py then deletes, at each τ, the atoms that pass both the judge and this test.
Standard library only.

    python3 examples/score_contrast.py --model qwen2.5:7b-instruct-q8_0
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
import json
import math
import os
from pathlib import Path
import random
import re
import sys
from threading import Lock

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_vgc import atom_from, read_lines, repair_tail, slug
from vgc import HYPERPARAMETERS, OllamaChatClient, ToolSchema, ToolSchemaAtomizer
from vgc.benchmarks import load_tasks, messages, score

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
NEIGHBOURS = 5
MIN_TAU = 0.5  # the lowest τ of vgc_contrast@τ: atoms scoring below it are never deleted, so are not tested
_WORD = re.compile(r"[a-z0-9]+")
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
# Words that every short MetaTool description shares ("Provides ... for your ..."); they would decide the neighbours.
STOPWORDS = frozenset("""a an and are as at be by can for from get gets help helps in into is it its of on or our
provide provides providing that the their this to tool tools plugin use used user users using with you your allows
information about any all also more other""".split())


def words(tool):
    """Lowercase words of the tool's name (split at camel case) and description, without STOPWORDS."""
    text = f"{_CAMEL.sub(' ', tool['name'])} {tool.get('description', '')}".lower()
    return [w for w in _WORD.findall(text) if w not in STOPWORDS]


class BM25:
    """BM25 over tools (name and description words); `rank(query)` gives tool names, best first, ties by name."""

    def __init__(self, tools, k1=1.5, b=0.75):
        self.docs = {t["name"]: Counter(words(t)) for t in tools}
        self.avg = sum(sum(c.values()) for c in self.docs.values()) / len(self.docs)
        df = Counter(w for c in self.docs.values() for w in c)
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}
        self.k1, self.b = k1, b

    def score(self, query, name):
        doc = self.docs[name]
        length = sum(doc.values())
        return sum(self.idf[w] * doc[w] * (self.k1 + 1) / (doc[w] + self.k1 * (1 - self.b + self.b * length / self.avg))
                   for w in query if w in doc)

    def rank(self, query):
        return sorted(self.docs, key=lambda name: (-self.score(query, name), name))


def query_words(text):
    return [w for w in _WORD.findall(text.lower()) if w not in STOPWORDS]


def bm25_neighbours(tools, k=NEIGHBOURS, k1=1.5, b=0.75):
    """{name: the k other tools most similar to it}, BM25 with each tool's text as the query against the others."""
    docs = {t["name"]: Counter(words(t)) for t in tools}
    avg = sum(sum(c.values()) for c in docs.values()) / len(docs)
    df = Counter(w for c in docs.values() for w in c)
    idf = {w: math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) for w, n in df.items()}

    def bm25(query, doc):
        length = sum(doc.values())
        return sum(idf[w] * doc[w] * (k1 + 1) / (doc[w] + k1 * (1 - b + b * length / avg)) for w in query if w in doc)

    out = {}
    for name, query in docs.items():
        ranked = sorted((n for n in docs if n != name), key=lambda n: (-bm25(query, docs[n]), n))
        out[name] = ranked[:k]
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    parser.add_argument("--queries", type=int, default=2, help="MetaTool queries per tool")
    parser.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    folder = RUNS / "vgc" / slug(args.model)
    path = folder / "contrast.jsonl"
    repair_tail(path)
    done = {r["fingerprint"] for r in read_lines(path)}
    tasks = load_tasks("metatool", ROOT / "data")
    tools = {t["name"]: t for t in tasks[0].tools}
    neighbours = bm25_neighbours(list(tools.values()))
    by_gold = {}
    for task in tasks:
        by_gold.setdefault(task.gold, []).append(task)
    scores = {r["fingerprint"]: r for r in read_lines(folder / "scores.jsonl")}
    atomizer = ToolSchemaAtomizer()
    client = OllamaChatClient(args.model, args.base_url, num_ctx=HYPERPARAMETERS.eval_num_ctx, max_tokens=64,
                              timeout=600.0)
    todo = [(ToolSchema(t).fingerprint(), t) for t in tools.values()]
    todo = [(fp, t) for fp, t in todo if fp not in done and fp in scores][:args.limit]
    print(f"contrast with {args.model}: {len(done)} done, {len(todo)} to go", flush=True)
    lock, count = Lock(), [0]

    def ask(task, tool, schema):
        candidates = [schema] + [tools[n] for n in neighbours[tool["name"]]]
        random.Random(f"{task.id}:{tool['name']}").shuffle(candidates)
        small = replace(task, tools=tuple(candidates))
        system, user = messages(small, candidates)
        return bool(score(small, client.complete(user, purpose="contrast", system=system))["selection"])

    def work(item):
        fp, tool = item
        queries = by_gold.get(tool["name"], [])[:args.queries]
        table = {atom_from(s["atom"]): s["score"] for s in scores[fp]["scores"]}
        try:
            full = [ask(q, tool, tool) for q in queries]
            atoms = []
            for atom, value in table.items():
                if value < MIN_TAU:
                    continue
                schema = atomizer.delete(ToolSchema(tool), [atom]).to_dict()
                correct = [ask(q, tool, schema) for q in queries]
                atoms.append({"atom": asdict(atom), "judge_score": value, "correct": correct,
                              "deletable": bool(queries) and all(full) and all(correct)})
        except RuntimeError as exc:
            print(f"  failed {tool['name']}: {exc}", flush=True)
            return
        row = {"fingerprint": fp, "name": tool["name"], "model": args.model, "neighbours": neighbours[tool["name"]],
               "queries": [q.id for q in queries], "full_correct": full, "atoms": atoms}
        with lock:
            client.records.clear()
            with path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            count[0] += 1
            if count[0] % 50 == 0 or count[0] == len(todo):
                print(f"  {count[0]}/{len(todo)} tools", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        list(executor.map(work, todo))
    missing = len(todo) - count[0]
    print(f"contrast done: {count[0]} tools, {missing} failed (retried on the next run)", flush=True)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
