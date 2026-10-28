"""Measure the peakedness of every benchmark tool's name for one model (RQ3), with the paper's (N, t, α).

For each unique tool schema the model sees the definition without its name and names it: once greedily and N times at
temperature t (seeds 1..N). vgc/peakedness.py turns the replies into peakedness (agreement with the greedy name),
name agreement and exact-name rate. One tool per line in runs/peakedness/<model>.jsonl; finished tools are skipped.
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
from vgc.benchmarks import DATASETS
from vgc.peakedness import name_prompt, peakedness

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")  # results root; another setting writes its own (e.g. runs_campuscluster)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    parser.add_argument("--samples", type=int, default=HYPERPARAMETERS.peakedness_samples)
    parser.add_argument("--temperature", type=float, default=HYPERPARAMETERS.peakedness_temperature)
    parser.add_argument("--alpha", type=float, default=HYPERPARAMETERS.peakedness_epsilon)
    parser.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS,
                        help="Only the tools of these datasets (default: every dataset)")
    parser.add_argument("--out", type=Path, default=RUNS / "peakedness")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"{slug(args.model)}.jsonl"
    repair_tail(path)
    done = {r["fingerprint"] for r in read_lines(path)}
    todo = [(k, v) for k, v in unique_tools(args.datasets).items() if k not in done][:args.limit]
    print(f"peakedness with {args.model}: {len(done)} done, {len(todo)} to go "
          f"(N={args.samples}, t={args.temperature}, alpha={args.alpha})", flush=True)
    client = OllamaChatClient(args.model, args.base_url, num_ctx=NUM_CTX, max_tokens=24, timeout=300.0)
    lock, count = Lock(), [0]

    def work(item):
        key, (tool, datasets) = item
        prompt = name_prompt(tool)
        try:
            greedy = client.complete(prompt, purpose="greedy", temperature=0.0, seed=0)
            samples = [client.complete(prompt, purpose="sample", temperature=args.temperature, seed=i)
                       for i in range(1, args.samples + 1)]
        except RuntimeError as exc:
            print(f"  failed {tool['name']}: {exc}", flush=True)
            return
        row = {"fingerprint": key, "name": tool["name"], "datasets": datasets, "model": args.model,
               "greedy": greedy.strip(), "samples": [s.strip() for s in samples],
               **peakedness(samples, greedy, tool["name"], args.alpha),
               "settings": {"samples": args.samples, "temperature": args.temperature, "alpha": args.alpha}}
        with lock:
            client.records.clear()
            with path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            count[0] += 1
            if count[0] % 100 == 0 or count[0] == len(todo):
                print(f"  {count[0]}/{len(todo)} tools", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        list(executor.map(work, todo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
