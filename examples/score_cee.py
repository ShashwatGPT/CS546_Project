"""VGC-CEE component 1 (AnalysisVGC Section 10, Exp 16): behavioural harm of every eligible atom, per target model.

For each tool whose home dataset (the first of DATASETS it appears in, as examples/build_next_round.py counts it) is in
--datasets, the target model:

    1. writes Q synthetic user requests from the full schema (vgc.cee.REQUEST_PROMPT, greedy, the eval seed);
    2. answers each request with the full schema in the home dataset's own prompt (the first task that holds the
       tool supplies the frame; MetaTool shows the tool among its 5 BM25 neighbours, examples/score_contrast.py, in a
       seeded order, since a one-tool MetaTool prompt cannot change its answer): the reference calls;
    3. answers the same requests with atom groups hidden, by vgc.cee.atom_harms' adaptive group testing.

No labels, no judge: a call counts as changed when its canonical parse (vgc.cee.canonical_call) differs from the
reference. One tool per line in runs/vgc/<model>/cee_harm_<dataset>.jsonl (or .s<K>of<N>.jsonl with --shard K/N); finished
tools, in any shard file, are skipped, so an interrupted unit resumes. A tool that fails is retried on the next run. Standard library only.

    python3 examples/score_cee.py --model qwen2.5:7b-instruct-q8_0 --datasets bfcl
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import random
import sys
from threading import Lock
import time

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_contrast import bm25_neighbours
from examples.score_vgc import read_lines, repair_tail, slug
from vgc import HYPERPARAMETERS, OllamaChatClient, ToolSchema, ToolSchemaAtomizer, coarsest
from vgc.benchmarks import DATASETS, load_tasks, messages
from vgc import cee

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
NUM_CTX = HYPERPARAMETERS.eval_num_ctx


def homes():
    """{fingerprint: (home dataset, first task holding it, tool)} and the MetaTool inventory."""
    out, metatool = {}, None
    for d in DATASETS:
        for task in load_tasks(d, ROOT / "data"):
            if d == "metatool" and metatool is None:
                metatool = task.tools
            for tool in task.tools:
                out.setdefault(ToolSchema(tool).fingerprint(), (d, task, tool))
    return out, metatool


class Tool:
    """One tool's prompts: the home task's frame, with the tool (and, on MetaTool, its neighbours) as the inventory."""

    def __init__(self, dataset, task, tool, neighbours):
        self.dataset, self.task, self.tool = dataset, task, tool
        self.others = neighbours  # MetaTool only; fixed schemas
        self.max_tokens = dict(HYPERPARAMETERS.eval_max_tokens)[dataset]

    def inventory(self, schema):
        if self.dataset != "metatool":
            return [schema]
        tools = [schema] + list(self.others)
        random.Random(f"cee:{self.tool['name']}").shuffle(tools)
        return tools

    def ask(self, client, schema, request):
        view = replace(self.task, tools=tuple(self.inventory(schema)), query=request, history=())
        system, user = messages(view, view.tools)
        try:
            reply = client.complete(user, purpose="cee_call", system=system, max_tokens=self.max_tokens)
        except RuntimeError:
            return None
        return cee.canonical_call(self.dataset, reply)


def score_tool(fp, entry, metatool, neighbours, atomizer, args):
    dataset, task, tool = entry
    client = OllamaChatClient(args.model, args.base_url, num_ctx=NUM_CTX, max_tokens=args.max_tokens,
                              timeout=args.timeout)
    others = [t for t in metatool if t["name"] in neighbours.get(tool["name"], ())] if dataset == "metatool" else []
    prompts = Tool(dataset, task, tool, others)
    requests = []
    for seed in (None, 1, 2):  # greedy with the eval seed first; resample only if too few requests were usable
        try:
            reply = client.complete(cee.request_prompt(tool, args.requests), purpose="cee_requests", max_tokens=1024,
                                    **({} if seed is None else {"seed": seed, "temperature": 0.7}))
        except RuntimeError as error:
            # Ollama aborts a reply that repeats one token (HTTP 500); a rerun reproduces it exactly, so it is an
            # answer without requests, not a failed tool: the next seed is tried, and a tool left with too few
            # requests is recorded as untestable below (every atom kept), as run_baselines keeps such a row as wrong.
            if "token repeat limit reached" not in str(error):
                raise
            continue
        requests += [r for r in cee.parse_requests(reply, args.requests, tool["name"]) if r not in requests]
        requests = requests[:args.requests]
        if len(requests) >= max(cee.MIN_INFORMATIVE, args.requests // 2):
            break
    reference = [prompts.ask(client, tool, r) for r in requests]
    schema = ToolSchema(tool)
    if sum(r is not None for r in reference) < cee.MIN_INFORMATIVE:  # untestable: keep every atom (conservative)
        harms = {a: 1.0 for a in atomizer.atomize(schema) if a.kind in cee.ELIGIBLE_KINDS}
        return {"fingerprint": fp, "name": tool["name"], "dataset": dataset, "model": args.model,
                "requests": requests, "reference": reference, "informative": sum(r is not None for r in reference),
                "uninformative": True, "harms": [{"atom": asdict(a), "harm": h} for a, h in harms.items()],
                "tests": [], "calls": len(client.records)}
    cache = {}

    def test(group):
        compressed = atomizer.delete(schema, coarsest(group)).to_dict()
        key = json.dumps(compressed, sort_keys=True)
        if key not in cache:
            cache[key] = cee.harm(reference, [prompts.ask(client, compressed, r) for r in requests])
        return cache[key]

    log = []
    harms = cee.atom_harms(atomizer.atomize(schema), test, log)
    return {"fingerprint": fp, "name": tool["name"], "dataset": dataset, "model": args.model, "requests": requests,
            "reference": reference, "informative": sum(r is not None for r in reference),
            "harms": [{"atom": asdict(a), "harm": h} for a, h in harms.items()], "tests": log,
            "calls": len(client.records),
            "usage": {"prompt_tokens": sum((r.get("usage") or {}).get("prompt_tokens") or 0 for r in client.records),
                      "completion_tokens": sum((r.get("usage") or {}).get("completion_tokens") or 0
                                               for r in client.records)}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True)
    parser.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    parser.add_argument("--requests", type=int, default=cee.DEFAULT_REQUESTS, help="synthetic requests per tool (Q)")
    parser.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    parser.add_argument("--max-tokens", type=int, default=512)
    parser.add_argument("--timeout", type=float, default=600.0)
    parser.add_argument("--limit", type=int, help="only the first N pending tools (smoke test)")
    parser.add_argument("--shard", default="0/1", help="K/N: only tools whose index in fingerprint order is K mod N, "
                        "written to cee_harm_<dataset>.s<K>of<N>.jsonl (so several jobs can share a dataset)")
    parser.add_argument("--out", type=Path, default=RUNS / "vgc")
    args = parser.parse_args(argv)
    folder = args.out / slug(args.model)
    folder.mkdir(parents=True, exist_ok=True)
    atomizer = ToolSchemaAtomizer()
    entries, metatool = homes()
    neighbours = bm25_neighbours(metatool)
    status = 0
    for dataset in args.datasets:
        k, n = map(int, args.shard.split("/"))
        path = folder / (f"cee_harm_{dataset}.jsonl" if n == 1 else f"cee_harm_{dataset}.s{k}of{n}.jsonl")
        repair_tail(path)
        done = {r["fingerprint"] for p in folder.glob(f"cee_harm_{dataset}.*jsonl") for r in read_lines(p)}
        mine = [fp for i, fp in enumerate(sorted(fp for fp, e in entries.items() if e[0] == dataset)) if i % n == k]
        todo = [fp for fp in mine if fp not in done]
        if args.limit:
            todo = todo[:args.limit]
        print(f"{args.model} {dataset}: {len(done)} done, {len(todo)} to go", flush=True)
        lock, count, failed = Lock(), [0], []

        def work(fp):
            start = time.perf_counter()
            try:
                row = score_tool(fp, entries[fp], metatool, neighbours, atomizer, args)
            except Exception as exc:  # one tool failing must not stop the rest; it is retried on the next run
                failed.append(fp)
                print(f"  failed {entries[fp][2]['name']}: {exc!r}", flush=True)
                return
            row["seconds"] = round(time.perf_counter() - start, 2)
            with lock:
                with path.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                count[0] += 1
                if count[0] % 50 == 0 or count[0] == len(todo):
                    print(f"  {count[0]}/{len(todo)} tools", flush=True)

        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            list(executor.map(work, todo))
        print(f"{dataset} done: {count[0]} tools, {len(failed)} failed", flush=True)
        status = status or (1 if failed else 0)
    return status


if __name__ == "__main__":
    sys.exit(main())
