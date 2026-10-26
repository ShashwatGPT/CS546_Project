"""Grow the BFCL sample from 300 items (150 simple, 150 multiple) to all 600 (400 simple, 200 multiple).

Writes data/bfcl/sample_600.json from the same pinned files (hashes checked) and checks that the 300 evaluated items
are in it unchanged. Truncation and LLMLingua-2 are run only on description texts that are not yet in
data/baselines/compressed_text.json, and token counts are added for the new task ids; existing entries are left as they
are (the script checks the recomputed counts match). Needs `transformers` and `llmlingua` (.venv-baselines).
Afterwards: examples/score_vgc.py (regenerate, judge, compress) and examples/build_vgc.py per model, then
examples/run_peakedness.py and examples/run_baselines.py --datasets bfcl.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.fetch_benchmarks import BFCL, fetch, jsonl, sha, write
from vgc import HYPERPARAMETERS
from vgc.baselines import apply_table, compressor_for, conditions, descriptions, parse_condition
from vgc.benchmarks import load_tasks, messages, tool_block

ROOT = Path(__file__).resolve().parent.parent


def extend_baseline_tables(dataset: str, tasks, device: str) -> None:
    """Truncate and LLMLingua-2-compress the descriptions not yet in data/baselines/compressed_text.json, and add
    token counts for `tasks`; existing entries are kept, and recomputed counts must match the stored ones."""
    baselines = ROOT / "data/baselines"
    table = json.loads((baselines / "compressed_text.json").read_text(encoding="utf-8"))
    texts = sorted({text for t in tasks for tool in t.tools for text in descriptions(tool)})
    new_texts = [t for t in texts if t not in table["first@0.5"]]
    print(f"{len(texts)} {dataset} descriptions, {len(new_texts)} new", flush=True)

    from llmlingua import PromptCompressor
    truncator = HFTokenizer(HYPERPARAMETERS.truncation_tokenizer)
    lingua_model = PromptCompressor(model_name=HYPERPARAMETERS.llmlingua2_model, use_llmlingua2=True,
                                    device_map=device)
    baseline_provenance = json.loads((baselines / "provenance.json").read_text())
    fallbacks = baseline_provenance.setdefault("llmlingua2_fallbacks", [])

    def lingua(text, ratio):
        try:
            return lingua_model.compress_prompt(text, rate=ratio)["compressed_prompt"]
        except Exception as exc:  # same fallback as build_baselines.py
            fallbacks.append({"text": text, "ratio": ratio, "error": repr(exc)})
            return text

    for condition in conditions():
        if parse_condition(condition)[0] in {"none", "no_desc"}:
            continue
        fn = compressor_for(condition, truncator, lingua)
        table[condition].update({text: fn(text) for text in new_texts})
    (baselines / "compressed_text.json").write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    baseline_provenance[f"{dataset}_extension"] = {"new_texts": len(new_texts), "distinct_texts": len(texts)}
    (baselines / "provenance.json").write_text(json.dumps(baseline_provenance, indent=2) + "\n", encoding="utf-8")

    path = baselines / "token_counts.json"
    counts = json.loads(path.read_text())
    for label, name in HYPERPARAMETERS.count_tokenizers:
        tokenizer = HFTokenizer(name)
        for condition in conditions():
            rows = counts[label].setdefault(dataset, {}).setdefault(condition, {})
            for task in tasks:
                tools = [apply_table(tool, condition, table) for tool in task.tools]
                system, user = messages(task, tools)
                row = [len(tokenizer.encode(tool_block(task, tools))),
                       len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                       + sum(len(tokenizer.encode(c)) for _, c in task.history)]
                if task.id in rows and rows[task.id] != row:
                    raise SystemExit(f"{label}/{condition}/{task.id}: recomputed count {row} != stored {rows[task.id]}")
                rows[task.id] = row
            longest = max(r[1] for r in rows.values())
            if longest + dict(HYPERPARAMETERS.eval_max_tokens)[dataset] + 64 > HYPERPARAMETERS.eval_num_ctx:
                raise SystemExit(f"{label}/{dataset}/{condition}: a prompt of {longest} tokens does not fit eval_num_ctx")
        print(f"{label}: counts for {len(tasks)} {dataset} tasks", flush=True)
    path.write_text(json.dumps(counts) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="mps")
    args = parser.parse_args(argv)
    folder = ROOT / "data/bfcl"
    provenance = json.loads((folder / "provenance.json").read_text())
    old = json.loads((folder / "sample_300.json").read_text())
    items = []
    for category in ("simple", "multiple"):
        questions_raw = fetch(f"{BFCL}/BFCL_v3_{category}.json")
        answers_raw = fetch(f"{BFCL}/possible_answer/BFCL_v3_{category}.json")
        source = provenance["sources"][category]
        if (sha(questions_raw), sha(answers_raw)) != (source["questions_sha256"], source["answers_sha256"]):
            raise SystemExit(f"BFCL {category} source changed since the 300-item sample was drawn")
        answers = {a["id"]: a["ground_truth"] for a in jsonl(answers_raw)}
        for q in sorted(jsonl(questions_raw), key=lambda q: int(q["id"].split("_")[-1])):
            items.append({"id": q["id"], "category": category, "question": q["question"],
                          "function": q["function"], "ground_truth": answers[q["id"]]})
    by_id = {item["id"]: item for item in items}
    for item in old:
        if by_id.get(item["id"]) != item:
            raise SystemExit(f"{item['id']} differs from the evaluated sample")
    digest = write(folder, f"sample_{len(items)}.json", items)
    provenance["extended"] = {"file": f"sample_{len(items)}.json", "items": len(items), "base": "sample_300.json",
                              "sampling": "every simple and multiple item, sorted by id per category",
                              "sample_sha256": digest}
    write(folder, "provenance.json", provenance)

    tasks = load_tasks("bfcl", ROOT / "data")
    assert len(tasks) == len(items), "point vgc/benchmarks.py BFCL_SAMPLE at the new file first"
    extend_baseline_tables("bfcl", tasks, args.device)
    return 0


if __name__ == "__main__":
    sys.exit(main())
