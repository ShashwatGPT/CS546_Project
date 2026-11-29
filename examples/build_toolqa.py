"""The compressed tool catalogues of the ToolQA experiment for one target model (docs/toolqa_plan.md, "Conditions").

Catalogue A is ToolQA's 13 tools; catalogue B adds the 12 BFCL distractors (data_toolqa/toolqa/distractors.json). For
each, eight conditions:

    none, no_desc
    vgc@0.8, vgc@0.5, vgc_text@0.8   from the stored tables (also vgc@0.95, vgc@0.9, vgc@0.7: the tau curve): the ToolQA tools' in runs_toolqa/vgc/<model> (scored with
                                     VGC_DATA_ROOT=data_toolqa), the distractors' in runs/vgc/<model> (the BFCL runs)
    vgc_kind_b                       descriptions at tau 0.8, parameter descriptions at 0.9, nothing else
    last@s                           every description cut to its last share r of tokens, r on a 0.02 grid chosen so
                                     that the catalogue's tokens are closest to vgc@0.8's
    random@s                         atoms deleted in a seeded random order until the catalogue's tokens are closest to
                                     vgc@0.8's (the pool is every atom VGC may delete)

Tokens are those of the tool block as the prompt renders it, with the model's own tokenizer. Writes
runs_toolqa/catalogues/<model>/<A|B>.json: {"conditions": {name: [schemas]}, "tokens": {name: n}, "matching": {...}}.
No model calls. Needs transformers (.venv-baselines).

    .venv-baselines/bin/python examples/build_toolqa.py --model qwen2.5:7b-instruct-q8_0
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.build_tier1 import DESCRIPTION_KINDS, KIND_TAUS, PARAM_KINDS
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import atom_from, read_lines
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at
from vgc.baselines import map_descriptions, truncate
from vgc.core import coarsest

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs_toolqa")
MAIN = ROOT / "runs"
DATA = ROOT / "data_toolqa/toolqa"
TABLED = ("vgc@0.8", "vgc@0.5", "vgc_text@0.8", "vgc@0.95", "vgc@0.9", "vgc@0.7")
TARGET = "vgc@0.8"


def block(tools):
    return json.dumps(list(tools), ensure_ascii=False, indent=2)


def build(model, catalogue, tools, scores, tables, tokenizer, truncator, atomizer):
    size = lambda ts: len(tokenizer.encode(block(ts)))
    fps = [ToolSchema(t).fingerprint() for t in tools]
    out = {"none": [json.loads(json.dumps(t)) for t in tools],
           "no_desc": [map_descriptions(t, lambda text: "") for t in tools]}
    for name in TABLED:
        out[name] = [tables[name][fp] for fp in fps]
    tau_d, tau_p = KIND_TAUS["vgc_kind_b"]
    out["vgc_kind_b"] = []
    for tool, fp in zip(tools, fps):
        kinds = lambda ks: [a for a in scores[fp] if a.kind in ks]
        chosen = coarsest(deletions_at(scores[fp], tau_d, kinds(DESCRIPTION_KINDS))
                          + deletions_at(scores[fp], tau_p, kinds(PARAM_KINDS)))
        out["vgc_kind_b"].append(atomizer.delete(ToolSchema(tool), chosen).to_dict())
    target = size(out[TARGET])

    best = None  # last@s
    for step in range(1, 50):
        r = step / 50
        candidate = [map_descriptions(t, lambda text: truncate(text, r, truncator, "last")) for t in tools]
        gap = abs(size(candidate) - target)
        if best is None or gap < best[0]:
            best = (gap, r, candidate)
    out["last@s"] = best[2]
    matching = {"target_tokens": target, "last_ratio": best[1]}

    pool = [(i, atom) for i, fp in enumerate(fps) for atom in scores[fp]]  # random@s
    random.Random(f"toolqa:random:{catalogue}").shuffle(pool)
    chosen = [[] for _ in tools]
    current = [json.loads(json.dumps(t)) for t in tools]
    pick, taken = (abs(size(current) - target), list(current), 0), 0
    for i, atom in pool:
        chosen[i].append(atom)
        current[i] = atomizer.delete(ToolSchema(tools[i]), coarsest(chosen[i])).to_dict()
        taken += 1
        n = size(current)
        if abs(n - target) < pick[0]:
            pick = (abs(n - target), list(current), taken)
        if n < target:
            break
    out["random@s"] = pick[1]
    matching["random_atoms"] = pick[2]
    tokens = {name: size(ts) for name, ts in out.items()}
    matching.update({"last_gap_tokens": tokens["last@s"] - target, "random_gap_tokens": tokens["random@s"] - target})
    folder = RUNS / "catalogues" / slug(model)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{catalogue}.json").write_text(json.dumps(
        {"model": model, "catalogue": catalogue, "tools": [t["name"] for t in tools], "conditions": out,
         "tokens": tokens, "matching": matching}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    none = tokens["none"]
    print(f"{model} catalogue {catalogue} ({len(tools)} tools, {none} tokens): "
          + ", ".join(f"{c} {100 * (1 - n / none):.1f}%" for c, n in tokens.items() if c != "none")
          + f"; last r = {best[1]:.2f}, random atoms = {pick[2]}", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True)
    args = parser.parse_args(argv)
    own = json.loads((DATA / "tools.json").read_text(encoding="utf-8"))
    distractors = json.loads((DATA / "distractors.json").read_text(encoding="utf-8"))
    mixed = own + distractors
    random.Random("toolqa:catalogue:B").shuffle(mixed)
    scores, tables = {}, {name: {} for name in TABLED}
    for root in (MAIN, RUNS):  # the ToolQA tools' own scores and tables come last
        folder = root / "vgc" / slug(args.model)
        wanted = {ToolSchema(t).fingerprint() for t in mixed}
        for row in read_lines(folder / "scores.jsonl"):
            if row["fingerprint"] in wanted:
                scores[row["fingerprint"]] = {atom_from(s["atom"]): s["score"] for s in row["scores"]}
        stored = json.loads((folder / "compressed_tools.json").read_text(encoding="utf-8"))
        for name in TABLED:
            tables[name].update({fp: v for fp, v in stored[name].items() if fp in wanted})
    missing = [t["name"] for t in mixed if ToolSchema(t).fingerprint() not in scores]
    if missing:
        raise SystemExit(f"{args.model}: no scores for {missing}")
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(args.model)])
    truncator = HFTokenizer(HYPERPARAMETERS.truncation_tokenizer)
    atomizer = ToolSchemaAtomizer()
    for catalogue, tools in (("A", own), ("B", mixed)):
        build(args.model, catalogue, tools, scores, tables, tokenizer, truncator, atomizer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
