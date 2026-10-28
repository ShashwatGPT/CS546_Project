"""E15 (TODOs.md, section 3b): a sheet of 200 atoms for two human annotators, to check the judge against people.

Atoms are sampled from one model's stored scores (runs/vgc/<model>/scores.jsonl, with regenerations.jsonl), stratified
by atom kind x judge-score bin: the 200 places are dealt round-robin over the non-empty strata in a seeded order, and
each stratum gives a seeded random sample. One row per atom: the tool's schema (context), the original atom, the target
model's regeneration, the judge's score and reason, and empty label columns. Standard library only.

    python3 examples/build_e15_sheet.py            # -> runs/labels/e15_sheet.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_vgc import atom_from, read_lines, slug, unique_tools
from vgc import ToolSchema
from vgc.judges import atom_value

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
BINS = ((0.0, 0.5, "<0.5"), (0.5, 0.8, "0.5-0.8"), (0.8, 0.95, "0.8-0.95"), (0.95, 1.01, ">=0.95"))
COLUMNS = ["sample_id", "model", "judge", "datasets", "tool", "fingerprint", "kind", "path", "judge_score", "score_bin",
           "original", "regenerated", "judge_reason", "schema", "label_annotator_1", "label_annotator_2", "notes"]


def score_bin(score):
    return next(name for lo, hi, name in BINS if lo <= score < hi)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="qwen2.5:7b-instruct-q8_0")
    parser.add_argument("--n", type=int, default=200)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--datasets", nargs="+", default=["metatool", "bfcl", "rotbench"])
    parser.add_argument("--out", type=Path, default=RUNS / "labels/e15_sheet.csv")
    args = parser.parse_args(argv)
    folder = RUNS / "vgc" / slug(args.model)
    tools = unique_tools(args.datasets)
    regenerated = {r["fingerprint"]: {json.dumps(a["atom"]["path"]): a["regenerated"] for a in r["atoms"]}
                   for r in read_lines(folder / "regenerations.jsonl") if r["fingerprint"] in tools}
    strata = {}
    for row in read_lines(folder / "scores.jsonl"):
        if row["fingerprint"] not in tools:
            continue
        reasons = {json.dumps(j["path"]): j["reason"] for j in row.get("judgements", [])}
        for s in row["scores"]:
            key = json.dumps(s["atom"]["path"])
            item = {"row": row, "atom": s["atom"], "score": s["score"], "reason": reasons.get(key, ""),
                    "regenerated": regenerated.get(row["fingerprint"], {}).get(key)}
            strata.setdefault((s["atom"]["kind"], score_bin(s["score"])), []).append(item)
    rng = random.Random(args.seed)
    keys = sorted(strata)
    for key in keys:
        rng.shuffle(strata[key])
    rng.shuffle(keys)
    picked, depth = [], 0
    while len(picked) < args.n and any(len(strata[k]) > depth for k in keys):
        for k in keys:
            if len(strata[k]) > depth and len(picked) < args.n:
                picked.append(strata[k][depth])
        depth += 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        for i, item in enumerate(picked, 1):
            row, atom = item["row"], atom_from(item["atom"])
            tool, datasets = tools[row["fingerprint"]]
            writer.writerow({
                "sample_id": f"e15_{i:03d}", "model": args.model, "judge": row["model"], "datasets": " ".join(datasets),
                "tool": row["name"], "fingerprint": row["fingerprint"], "kind": atom.kind,
                "path": "/".join(map(str, atom.path)), "judge_score": item["score"], "score_bin": score_bin(item["score"]),
                "original": json.dumps(atom_value(ToolSchema(tool), atom), ensure_ascii=False),
                "regenerated": json.dumps(item["regenerated"], ensure_ascii=False), "judge_reason": item["reason"],
                "schema": json.dumps(tool, ensure_ascii=False), "label_annotator_1": "", "label_annotator_2": "",
                "notes": ""})
    counts = {}
    for item in picked:
        key = (item["atom"]["kind"], score_bin(item["score"]))
        counts[key] = counts.get(key, 0) + 1
    print(f"Wrote {len(picked)} atoms from {len(strata)} strata to {args.out}")
    for key in sorted(counts):
        print(f"  {key[0]:28s} {key[1]:9s} {counts[key]:3d} of {len(strata[key])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
