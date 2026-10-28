"""E24 (TODOs.md 3b): an EASYTOOL-style baseline, each tool's description text rewritten by the target model itself.

EASYTOOL (Yuan et al., NAACL 2025) turns tool documentation into concise, uniform instructions. Here the target model
rewrites the descriptions only: the tool description and every parameter description, in one request per tool, at
temperature 0. The call contract (name, property keys, types, required, enums, defaults) is not shown as editable and
is never changed. A reply that is not a JSON list of one string per description is retried once with a reminder; if it
still fails, the tool keeps its original text and the failure is recorded. One tool per line in
runs/vgc/<model>/easytool.jsonl ([original, rewrite] pairs); finished tools are skipped. examples/build_tier1.py turns
the rewrites into the `easytool` condition. Standard library only.

    python3 examples/rewrite_easytool.py --model qwen2.5:7b-instruct-q8_0
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
from threading import Lock

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_vgc import NUM_CTX, read_lines, repair_tail, slug, unique_tools
from vgc import HYPERPARAMETERS, OllamaChatClient
from vgc.baselines import descriptions
from vgc.benchmarks import DATASETS, extract_json

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
PROMPT = """You are rewriting the documentation of a tool that a language model will call, in the style of EASYTOOL:
make each description concise and clear, keeping what a model needs to use the tool correctly (what the tool does;
for a parameter, its meaning, format and constraints). Remove redundancy, marketing and filler. Do not add facts that
are not in the original. Keep each description in its own entry.

Tool name: {name}
Descriptions (a JSON list; the first is usually the tool's, the rest its parameters'):
{texts}

Reply with only a JSON list of {n} strings: the rewritten descriptions, in the same order."""
RETRY = "\n\nYour previous reply was not a JSON list of exactly {n} strings. Reply with only that list."


def rewrite(client, tool):
    texts = list(dict.fromkeys(descriptions(tool)))  # each distinct text once, in order
    if not texts:
        return [], 0
    prompt = PROMPT.format(name=tool["name"], texts=json.dumps(texts, ensure_ascii=False, indent=1), n=len(texts))
    for attempt in range(2):
        reply = client.complete(prompt + (RETRY.format(n=len(texts)) if attempt else ""), purpose="easytool")
        value = extract_json(reply)
        if isinstance(value, list) and len(value) == len(texts) and all(isinstance(v, str) and v.strip() for v in value):
            return [[t, v.strip()] for t, v in zip(texts, value)], 0
    return [[t, t] for t in texts], 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    parser.add_argument("--datasets", nargs="+", default=["metatool", "bfcl", "rotbench"], choices=DATASETS)
    parser.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    path = RUNS / "vgc" / slug(args.model) / "easytool.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    repair_tail(path)
    done = {r["fingerprint"] for r in read_lines(path)}
    todo = [(k, v) for k, v in unique_tools(args.datasets).items() if k not in done][:args.limit]
    print(f"easytool rewrites with {args.model}: {len(done)} done, {len(todo)} to go", flush=True)
    client = OllamaChatClient(args.model, args.base_url, num_ctx=NUM_CTX, max_tokens=2048, timeout=600.0)
    lock, count, failed = Lock(), [0], [0]

    def work(item):
        key, (tool, datasets) = item
        try:
            pairs, failures = rewrite(client, tool)
        except RuntimeError as exc:
            print(f"  failed {tool['name']}: {exc}", flush=True)
            return
        row = {"fingerprint": key, "name": tool["name"], "datasets": datasets, "model": args.model,
               "rewrites": pairs, "failures": failures}
        with lock:
            client.records.clear()
            with path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            count[0] += 1
            failed[0] += failures
            if count[0] % 100 == 0 or count[0] == len(todo):
                print(f"  {count[0]}/{len(todo)} tools, {failed[0]} kept their original text", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        list(executor.map(work, todo))
    missing = len(todo) - count[0]
    print(f"easytool done: {count[0]} tools, {missing} failed (retried on the next run)", flush=True)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
