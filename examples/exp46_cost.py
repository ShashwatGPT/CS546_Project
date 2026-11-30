"""Exp 46 (= the planned Exp 27, 2026-11-30, no model calls): what does verification cost, and after how many queries
does it pay for itself?

Verification is a one-off per (model, tool): one rebuild call per atom by the target model (regenerations.jsonl usage)
and one judge call per text atom by the 4B judge (scores.jsonl usage). Each query then sends the compressed schema
instead of the full one. Per model and dataset (the tools the dataset uses):
  verify_target_tokens, verify_judge_tokens: prompt + completion tokens of the one-off verification;
  saved_per_query: mean schema tokens saved per query by vgc@0.8, vgc_kind_b and (BFCL, RoTBench) vgc_kind_b_rmopt;
  break_even_queries = verification tokens / saved_per_query (target-model tokens only, and target + judge), for
  the dataset's whole catalogue;
  break_even_calls_per_tool = (verification tokens per tool) / (tokens saved per call of that tool), using the
  catalogue averages: how many times a tool must be called before its one-off verification has paid for itself.

    python3 examples/exp46_cost.py  ->  runs/analysis/exp46_cost.csv
"""
import csv, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
DATASETS = ("metatool", "bfcl", "rotbench", "rotbench_noisy")
CONDS = ("vgc@0.8", "vgc_kind_b", "vgc_kind_b_rmopt")


def lines(p):
    with open(p, encoding="utf-8") as f:
        for l in f:
            l = l.strip()
            if l:
                try:
                    yield json.loads(l)
                except ValueError:
                    continue


def tokens(u):
    if isinstance(u, str):
        u = json.loads(u.replace("'", '"'))
    return (u or {}).get("prompt_tokens", 0) + (u or {}).get("completion_tokens", 0), (u or {}).get("requests", 0)


import sys
sys.path.insert(0, str(ROOT))
from vgc import ToolSchema
from vgc.benchmarks import load_tasks
TOOLS = {}
for d in DATASETS:
    ts = load_tasks(d, ROOT / "data")
    fps = {ToolSchema(t).fingerprint() for task in ts for t in task.tools}
    TOOLS[d] = (len(fps), sum(len(task.tools) for task in ts) / len(ts))   # distinct tools, tools per query
summary = list(csv.DictReader(open(ROOT / "runs/baselines/summary.csv")))
out = []
for m in MODELS:
    v = ROOT / "runs/vgc" / m
    if not (v / "regenerations.jsonl").exists():
        continue
    reg, jud = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for r in lines(v / "regenerations.jsonl"):
        ds = r.get("datasets") or []
        ds = json.loads(ds.replace("'", '"')) if isinstance(ds, str) else ds
        t, n = tokens(r.get("usage"))
        for d in ds:
            reg[d][0] += t; reg[d][1] += n
    for r in lines(v / "scores.jsonl"):
        ds = r.get("datasets") or []
        ds = json.loads(ds.replace("'", '"')) if isinstance(ds, str) else ds
        t, n = tokens(r.get("usage"))
        for d in ds:
            jud[d][0] += t; jud[d][1] += n
    for d in DATASETS:
        rows = {x["condition"]: x for x in summary if x["model"] == m and x["dataset"] == d}
        if "none" not in rows:
            continue
        t0 = float(rows["none"]["schema_tokens"])
        for c in CONDS:
            if c not in rows:
                continue
            saved = t0 - float(rows[c]["schema_tokens"])
            vt, vj = reg[d][0], jud[d][0]
            out.append({"model": m, "dataset": d, "condition": c, "queries_in_dataset": rows["none"]["n"],
                        "verify_target_calls": reg[d][1], "verify_target_tokens": vt,
                        "verify_judge_calls": jud[d][1], "verify_judge_tokens": vj,
                        "schema_tokens_none_per_query": round(t0, 1), "saved_per_query": round(saved, 1),
                        "break_even_queries_target": round(vt / saved, 1) if saved > 0 else "",
                        "break_even_queries_target_plus_judge": round((vt + vj) / saved, 1) if saved > 0 else "",
                        "distinct_tools": TOOLS[d][0], "tools_per_query": round(TOOLS[d][1], 2),
                        # per tool: its own verification over its own saving per call (catalogue averages)
                        "break_even_calls_per_tool_target": round((vt / TOOLS[d][0]) / (saved / TOOLS[d][1]), 1) if saved > 0 else "",
                        "break_even_calls_per_tool_target_plus_judge": round(((vt + vj) / TOOLS[d][0]) / (saved / TOOLS[d][1]), 1) if saved > 0 else ""})
with open(ROOT / "runs/analysis/exp46_cost.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out:
    if r["condition"] == "vgc_kind_b":
        print(r["model"][:12], r["dataset"], "per-dataset", r["break_even_queries_target"], "| per tool", r["break_even_calls_per_tool_target"], r["break_even_calls_per_tool_target_plus_judge"], "| tools", r["distinct_tools"], r["tools_per_query"])
