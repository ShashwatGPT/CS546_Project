"""Exp 37 (pilot, no GPU): how much atom-to-atom dependency the Exp 33 re-scoring rows already reveal (BFCL, 7B/8B).

The first step of each greedy path deletes the tool's top-scoring atom b and re-scores the rest on the reduced schema.
An atom a that passed tau with b present (independent score >= tau) but fails it once b is gone is recoverable only
through b: an edge b -> a of a dependency graph. Plain VGC deletes both when both pass, losing a's information.
Counted per tau: tools whose top atom passes, tools where removing it sinks another passing atom, the sunk pairs as a
share of the other passing atoms re-scored, and the opposite moves (a rises from below tau to at least tau).
Only the first step is used, so each edge is a single-deletion effect. Score changes include judge and regeneration
variation, so a sunk pair is evidence of dependency, not proof.

    python3 examples/exp37_dependencies.py   ->  runs/analysis/exp37_dependencies.csv
"""
import collections, csv, glob, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0")
rows_out = []
for m in MODELS:
    paths = [json.loads(l) for f in sorted(glob.glob(str(ROOT / f"runs/vgc/{m}/greedy/bfcl.s*.jsonl"))) for l in open(f)]
    for tau in (0.95, 0.8, 0.5):
        tools = dep = sunk = rose = passing = below = 0
        kinds = collections.Counter()
        for r in paths:
            if not r["steps"] or r["steps"][0]["score"] < tau:
                continue
            tools += 1
            rs = [x for x in r["steps"][0]["rescored"] if x["before"] is not None]
            s = [x for x in rs if x["before"] >= tau and x["score"] < tau]
            passing += sum(x["before"] >= tau for x in rs)
            below += sum(x["before"] < tau for x in rs)
            rose += sum(x["before"] < tau <= x["score"] for x in rs)
            sunk += len(s); dep += bool(s)
            kinds.update(x["atom"]["kind"] for x in s)
        rows_out.append({"model": m, "tau": tau, "tools": tools, "tools_with_dependency": dep,
                         "share_tools": round(dep / max(1, tools), 4), "sunk_pairs": sunk, "passing_rescored": passing,
                         "share_sunk": round(sunk / max(1, passing), 4), "rose": rose, "below_rescored": below,
                         "top_sunk_kinds": "; ".join(f"{k} {v}" for k, v in kinds.most_common(3))})
out = ROOT / "runs/analysis/exp37_dependencies.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0])); w.writeheader(); w.writerows(rows_out)
for r in rows_out:
    print(r)
