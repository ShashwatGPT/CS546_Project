"""E24 (TODOs.md 3b): the Selective-Context baseline (Li et al., 2023), `selective_context@r`, r in {0.75, 0.5, 0.25}.

Each description text is scored by GPT-2 (openai-community/gpt2, revision pinned in environment.lock.campuscluster.json):
a token's self-information is -log p(token | the text before it), and, as in Selective-Context, a lexical unit's is the
sum over its tokens. The units are words (GPT-2 tokens merged at each token that starts with a space). The words with
the most self-information are kept, in their original order, until the kept text has the share r of the text's tokens,
counted with the Qwen2.5 tokenizer like the other baselines (`kept_tokens`). The log-probabilities are GPT-2's, not the
target model's. The call contract is untouched: only description text changes.

Writes runs/text_baselines/compressed_text_extra.json ({condition: {text: compressed}}, like data/baselines) and
token_counts_extra.json ({tokenizer label: {dataset: {condition: rows}}}), which examples/run_baselines.py reads next to
data/baselines (left untouched). Needs torch and transformers (.venv-baselines).

    .venv-baselines/bin/python examples/build_selective_context.py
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
from vgc import HYPERPARAMETERS
from vgc.baselines import apply_table, descriptions, kept_tokens
from vgc.benchmarks import load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
RATIOS = (0.75, 0.5, 0.25)
SCORER = "openai-community/gpt2"


def self_information(model, tokenizer, text, device):
    """GPT-2 token ids of `text` and each token's self-information (the first token is conditioned on <|endoftext|>)."""
    import torch
    ids = tokenizer.encode(text)
    if not ids:
        return [], []
    window = 1023  # GPT-2's context is 1,024 positions, one taken by the leading <|endoftext|>
    info = []
    with torch.no_grad():
        for start in range(0, len(ids), window):
            chunk = [tokenizer.eos_token_id] + ids[start:start + window]
            logits = model(torch.tensor([chunk], device=device)).logits[0, :-1]
            logp = torch.log_softmax(logits.float(), dim=-1)
            info += (-logp[torch.arange(len(chunk) - 1), torch.tensor(chunk[1:], device=device)]).tolist()
    return ids, info


def words(ids, gpt2):
    """GPT-2 token positions grouped into words: a new word starts at each token that begins with a space."""
    groups = []
    for i, token in enumerate(gpt2.convert_ids_to_tokens(ids)):
        if not groups or token.startswith("\u0120") or token.startswith("\u010a"):  # GPT-2's space and newline marks
            groups.append([])
        groups[-1].append(i)
    return groups


def compress(text, ratio, ids, info, gpt2, counter):
    """Keep the most informative words, in order, until the kept text has `ratio` of the Qwen2.5 tokens."""
    want = kept_tokens(len(counter.encode(text)), ratio)
    if not ids or want >= len(counter.encode(text)):
        return text
    groups = words(ids, gpt2)
    order = sorted(range(len(groups)), key=lambda g: (-sum(info[i] for i in groups[g]), g))
    kept = set()
    for g in order:
        kept.add(g)
        out = gpt2.decode([ids[i] for k in sorted(kept) for i in groups[k]]).strip()
        if len(counter.encode(out)) >= want:
            return out
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--datasets", nargs="+", default=["metatool", "bfcl", "rotbench"])
    parser.add_argument("--out", type=Path, default=RUNS / "text_baselines")
    args = parser.parse_args(argv)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    device = "cuda" if torch.cuda.is_available() else "cpu"
    gpt2 = AutoTokenizer.from_pretrained(SCORER)
    model = AutoModelForCausalLM.from_pretrained(SCORER).to(device).eval()
    counter = HFTokenizer(HYPERPARAMETERS.truncation_tokenizer)
    tasks = {d: load_tasks(d, ROOT / "data") for d in args.datasets}
    texts = sorted({text for ts in tasks.values() for t in ts for tool in t.tools for text in descriptions(tool)})
    print(f"{len(texts)} distinct descriptions; GPT-2 on {device}", flush=True)
    start = time.perf_counter()
    scored = {text: self_information(model, gpt2, text, device) for text in texts}
    table = {f"selective_context@{r:g}": {text: compress(text, r, *scored[text], gpt2, counter) for text in texts}
             for r in RATIOS}
    print(f"compressed in {time.perf_counter() - start:.0f}s", flush=True)
    counts = {}
    for label, name in HYPERPARAMETERS.count_tokenizers:
        tokenizer = HFTokenizer(name)
        for d, ts in tasks.items():
            for condition in table:
                rows = {}
                for task in ts:
                    tools = [apply_table(tool, condition, table) for tool in task.tools]
                    system, user = messages(task, tools)
                    rows[task.id] = [len(tokenizer.encode(tool_block(task, tools))),
                                     len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                     + sum(len(tokenizer.encode(c)) for _, c in task.history)]
                counts.setdefault(label, {}).setdefault(d, {})[condition] = rows
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "compressed_text_extra.json").write_text(json.dumps(table, ensure_ascii=False) + "\n", encoding="utf-8")
    (args.out / "token_counts_extra.json").write_text(json.dumps(counts) + "\n")
    (args.out / "selective_context.json").write_text(json.dumps({
        "scorer": SCORER, "device": device, "units": "words (GPT-2 tokens merged at word starts), self-information summed", "log_probs": "GPT-2 (not the target model)",
        "ratio_counted_with": HYPERPARAMETERS.truncation_tokenizer, "ratios": RATIOS, "texts": len(texts),
        "datasets": args.datasets}, indent=2) + "\n")
    base = json.loads((ROOT / "data/baselines/token_counts.json").read_text())
    for label in counts:
        for d in counts[label]:
            none = sum(r[0] for r in base[label][d]["none"].values())
            print(label, d, " ".join(f"{c}={1 - sum(r[0] for r in rows.values()) / none:.3f}"
                                     for c, rows in counts[label][d].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
