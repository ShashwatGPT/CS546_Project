"""Precompute the baseline-compressed descriptions and schema token counts for every benchmark task.

Needs `transformers` and `llmlingua` (see CODE_OVERVIEW.md for the environment); everything else in the repo stays
standard library. Writes data/baselines/compressed_text.json ({condition: {original: compressed}}),
data/baselines/token_counts.json ({tokenizer: {dataset: {condition: {task id: [tool block, full prompt]}}}}) and
data/baselines/provenance.json (library versions, devices, timings and any LLMLingua-2 fallbacks).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import HYPERPARAMETERS
from vgc.baselines import apply_table, compressor_for, conditions, descriptions, parse_condition
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")  # benchmark files; Exp 26 reads data_heldout


class HFTokenizer:
    """`encode`/`decode` without special tokens, as the truncation baselines expect."""

    def __init__(self, name: str):
        from transformers import AutoTokenizer
        self.inner = AutoTokenizer.from_pretrained(name)

    def encode(self, text):
        return self.inner.encode(text, add_special_tokens=False)

    def decode(self, ids):
        return self.inner.decode(ids, skip_special_tokens=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DATA / "baselines")
    parser.add_argument("--device", default="mps")
    parser.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    args = parser.parse_args(argv)
    import torch
    import transformers
    import llmlingua
    from llmlingua import PromptCompressor

    tasks = {d: load_tasks(d, DATA) for d in args.datasets}
    texts = sorted({text for ts in tasks.values() for t in ts for tool in t.tools for text in descriptions(tool)})
    print(f"{len(texts)} distinct descriptions across {sum(map(len, tasks.values()))} tasks.", flush=True)

    truncator = HFTokenizer(HYPERPARAMETERS.truncation_tokenizer)
    lingua_model = PromptCompressor(model_name=HYPERPARAMETERS.llmlingua2_model, use_llmlingua2=True,
                                    device_map=args.device)
    fallbacks = []

    def lingua(text, ratio):
        try:
            out = lingua_model.compress_prompt(text, rate=ratio)["compressed_prompt"]
        except Exception as exc:  # LLMLingua-2 fails on some very short inputs; keep the text and record it
            fallbacks.append({"text": text, "ratio": ratio, "error": repr(exc)})
            return text
        return out

    table, timing = {}, {}
    for condition in conditions():
        method, _ = parse_condition(condition)
        if method in {"none", "no_desc"}:
            continue
        fn = compressor_for(condition, truncator, lingua)
        start = time.perf_counter()
        table[condition] = {text: fn(text) for text in texts}
        timing[condition] = {"seconds": time.perf_counter() - start, "texts": len(texts)}
        print(f"  {condition}: {timing[condition]['seconds']:.1f}s", flush=True)

    counts, longest = {}, {}
    for label, name in HYPERPARAMETERS.count_tokenizers:
        tokenizer = HFTokenizer(name)
        counts[label] = {}
        for dataset, ts in tasks.items():
            counts[label][dataset] = {}
            for condition in conditions():
                rows = {}
                for task in ts:
                    tools = [apply_table(tool, condition, table) for tool in task.tools]
                    system, user = messages(task, tools)
                    rows[task.id] = [len(tokenizer.encode(tool_block(task, tools))),
                                     len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                       + sum(len(tokenizer.encode(c)) for _, c in task.history)]
                counts[label][dataset][condition] = rows
                longest[f"{label}/{dataset}"] = max(longest.get(f"{label}/{dataset}", 0), max(r[1] for r in rows.values()))
    budget = dict(HYPERPARAMETERS.eval_max_tokens)
    for key, n in longest.items():
        if n + budget[key.split("/")[1]] + 64 > HYPERPARAMETERS.eval_num_ctx:
            raise SystemExit(f"{key}: a prompt of {n} tokens does not fit eval_num_ctx={HYPERPARAMETERS.eval_num_ctx}")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "compressed_text.json").write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (args.out / "token_counts.json").write_text(json.dumps(counts) + "\n", encoding="utf-8")
    (args.out / "provenance.json").write_text(json.dumps({
        "truncation_tokenizer": HYPERPARAMETERS.truncation_tokenizer, "llmlingua2_model": HYPERPARAMETERS.llmlingua2_model,
        "count_tokenizers": dict(HYPERPARAMETERS.count_tokenizers), "ratios": HYPERPARAMETERS.baseline_ratios,
        "conditions": conditions(), "distinct_texts": len(texts), "timing": timing, "longest_prompt_tokens": longest,
        "llmlingua2_fallbacks": fallbacks, "device": args.device,
        "versions": {"python": platform.python_version(), "torch": torch.__version__,
                     "transformers": transformers.__version__, "llmlingua": getattr(llmlingua, "__version__", "0.2.2")},
        "machine": platform.platform()}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.out}; longest prompts (tokens): {longest}; LLMLingua-2 fallbacks: {len(fallbacks)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
