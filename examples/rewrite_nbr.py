"""Exp 43 (HANDOFF 3c): each MetaTool tool's description rewritten by the target model so that it keeps what tells
the tool apart from its 5 nearest neighbours (runs/analysis/exp43_neighbours.json, from examples/exp43_step0.py).

One request per tool at temperature 0; the reply is the new description (one short paragraph). A reply that is empty
or longer than the original is retried once; if it still fails, the tool keeps its original text and the failure is
recorded. One tool per line in runs/vgc/<model>/nbr_rewrite.jsonl; finished tools are skipped, so a killed run resumes.
`examples/build_next.py --exp 43r --model <m>` turns the rewrites into the `nbr_rewrite` condition (no GPU).
Standard library only (the GPU is used by the Ollama server).

    python3 examples/rewrite_nbr.py --model qwen2.5:7b-instruct-q8_0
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

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
PROMPT = """A language model must pick the right tool from a long list of similar tools, reading only each tool's name
and description. Rewrite the description of the tool below so that it is as short as possible while keeping
everything that distinguishes it from the similar tools listed after it. Drop what all of them share. Do not add facts
that are not in the original description.

Tool: {name}
Description: {desc}

Similar tools:
{nbrs}

Reply with only the new description, no quotes and no preamble."""
RETRY = "\n\nYour previous reply was empty or longer than the original. Reply with only a shorter description."


def rewrite(client, tool, nbrs):
    desc = tool.get("description", "") or ""
    prompt = PROMPT.format(name=tool["name"], desc=desc, nbrs="\n".join(f"- {n['name']}: {n.get('description', '')}" for n in nbrs))
    for attempt in range(2):
        reply = client.complete(prompt + (RETRY if attempt else ""), purpose="nbr_rewrite").strip().strip('"').strip()
        if reply and len(reply) < len(desc):
            return reply, 0
    return desc, 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    ap.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    ap.add_argument("--limit", type=int, help="first N tools only (smoke test)")
    args = ap.parse_args(argv)
    nb = json.loads((ROOT / "runs/analysis/exp43_neighbours.json").read_text())["neighbours"]
    tools = {k: v for k, v in unique_tools(["metatool"]).items()}
    by_name = {v[0]["name"]: v[0] for v in tools.values()}
    path = RUNS / "vgc" / slug(args.model) / "nbr_rewrite.jsonl"
    repair_tail(path)
    done = {r["fingerprint"] for r in read_lines(path)}
    todo = [(k, v) for k, v in tools.items() if k not in done][:args.limit]
    print(f"nbr_rewrite with {args.model}: {len(done)} done, {len(todo)} to go", flush=True)
    client = OllamaChatClient(args.model, args.base_url, num_ctx=NUM_CTX, max_tokens=512, timeout=600.0)
    lock = Lock()

    def work(item):
        key, (tool, datasets) = item
        try:
            new, failed = rewrite(client, tool, [by_name[n] for n in nb.get(tool["name"], []) if n in by_name])
        except RuntimeError as exc:
            print(f"  failed {tool['name']}: {exc}", flush=True)
            return
        with lock:
            client.records.clear()
            with path.open("a", encoding="utf-8") as s:
                s.write(json.dumps({"fingerprint": key, "name": tool["name"], "model": args.model,
                                    "original": tool.get("description", ""), "rewrite": new, "failures": failed},
                                   ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        list(ex.map(work, todo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
