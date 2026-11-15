"""Exp 8 (AnalysisVGC Section 10.3, 2026-11-15): light baselines at r = 0.9, where VGC's high-τ points sit.

    last@0.9, llmlingua2@0.9   as examples/build_baselines.py builds the other ratios (truncation tokenizer; LLMLingua-2
                               model of vgc/config.py, falling back to the text on the inputs it fails on)
    selective_context@0.9      as examples/build_selective_context.py (GPT-2 self-information, words kept in order)

Appends to runs/text_baselines/compressed_text_extra.json and token_counts_extra.json, which examples/run_baselines.py
reads next to data/baselines (left untouched); entries already there must come out unchanged. The LLMLingua-2 fallbacks
and timings go to runs/text_baselines/light_baselines.json. Needs torch, transformers and llmlingua (.venv-baselines).

    .venv-baselines/bin/python examples/build_light_baselines.py
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.build_selective_context import SCORER, compress, self_information
from vgc import HYPERPARAMETERS
from vgc.baselines import apply_table, descriptions, truncate
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
RATIO = 0.9
CONDITIONS = (f"last@{RATIO:g}", f"llmlingua2@{RATIO:g}", f"selective_context@{RATIO:g}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=RUNS / "text_baselines")
    args = parser.parse_args(argv)
    import torch
    from llmlingua import PromptCompressor
    from transformers import AutoModelForCausalLM, AutoTokenizer
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tasks = {d: load_tasks(d, ROOT / "data") for d in DATASETS}
    texts = sorted({text for ts in tasks.values() for t in ts for tool in t.tools for text in descriptions(tool)})
    print(f"{len(texts)} distinct descriptions on {device}", flush=True)
    truncator = HFTokenizer(HYPERPARAMETERS.truncation_tokenizer)
    table, timing, fallbacks = {}, {}, []

    start = time.perf_counter()
    table[CONDITIONS[0]] = {text: truncate(text, RATIO, truncator, "last") for text in texts}
    timing[CONDITIONS[0]] = time.perf_counter() - start

    start = time.perf_counter()
    lingua = PromptCompressor(model_name=HYPERPARAMETERS.llmlingua2_model, use_llmlingua2=True, device_map=device)

    def compress_lingua(text):
        try:
            return lingua.compress_prompt(text, rate=RATIO)["compressed_prompt"]
        except Exception as exc:  # as build_baselines: keep the text and record it
            fallbacks.append({"text": text, "ratio": RATIO, "error": repr(exc)})
            return text
    table[CONDITIONS[1]] = {text: compress_lingua(text) for text in texts}
    timing[CONDITIONS[1]] = time.perf_counter() - start
    del lingua

    start = time.perf_counter()
    gpt2 = AutoTokenizer.from_pretrained(SCORER)
    model = AutoModelForCausalLM.from_pretrained(SCORER).to(device).eval()
    table[CONDITIONS[2]] = {text: compress(text, RATIO, *self_information(model, gpt2, text, device), gpt2, truncator)
                            for text in texts}
    timing[CONDITIONS[2]] = time.perf_counter() - start

    counts = {}
    for label, name in HYPERPARAMETERS.count_tokenizers:
        tokenizer = HFTokenizer(name)
        for d, ts in tasks.items():
            for condition in CONDITIONS:
                rows = {}
                for task in ts:
                    tools = [apply_table(tool, condition, table) for tool in task.tools]
                    system, user = messages(task, tools)
                    rows[task.id] = [len(tokenizer.encode(tool_block(task, tools))),
                                     len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                     + sum(len(tokenizer.encode(c)) for _, c in task.history)]
                counts.setdefault(label, {}).setdefault(d, {})[condition] = rows

    # Append only
    text_path, count_path = args.out / "compressed_text_extra.json", args.out / "token_counts_extra.json"
    old_text = json.loads(text_path.read_text(encoding="utf-8"))
    old_counts = json.loads(count_path.read_text())
    clash = [c for c in CONDITIONS if c in old_text and old_text[c] != table[c]]
    if clash:
        raise SystemExit(f"existing tables would change: {clash}")
    merged_text = {**old_text, **{c: table[c] for c in CONDITIONS}}
    for label, by_d in counts.items():
        for d, by_c in by_d.items():
            for c, rows in by_c.items():
                prev = old_counts.get(label, {}).get(d, {}).get(c)
                if prev is not None and prev != rows:
                    raise SystemExit(f"token counts of {label}/{d}/{c} would change")
                old_counts.setdefault(label, {}).setdefault(d, {})[c] = rows
    for path, data in ((text_path, merged_text), (count_path, old_counts)):
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")
        temporary.replace(path)
    (args.out / "light_baselines.json").write_text(json.dumps({
        "conditions": CONDITIONS, "texts": len(texts), "device": device, "seconds": timing,
        "llmlingua2_model": HYPERPARAMETERS.llmlingua2_model, "selective_context_scorer": SCORER,
        "truncation_tokenizer": HYPERPARAMETERS.truncation_tokenizer, "llmlingua2_fallbacks": fallbacks}, indent=2) + "\n")
    base = json.loads((ROOT / "data/baselines/token_counts.json").read_text())
    for label in counts:
        for d in counts[label]:
            none = sum(r[0] for r in base[label][d]["none"].values())
            print(label, d, " ".join(f"{c}={1 - sum(r[0] for r in rows.values()) / none:.3f}"
                                     for c, rows in counts[label][d].items()))
    print(f"LLMLingua-2 fallbacks: {len(fallbacks)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
