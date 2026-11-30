"""Exp 48 step 1 (2026-11-30, no model calls): after dense top-k retrieval on MetaTool, how much more could compressing
the retrieved tools save at no accuracy loss?

From the stored rows (runs/baselines/<model>/metatool/): for each retriever and k, the arm `dense<k>` (or `bm25top<k>`)
sends the top-k tools uncompressed; arms `<arm>_vgc_kind_b`, `<arm>_vgc_text@0.8`, `<arm>_vgc@0.5` compress them.
Per model and (retriever, k), against the uncompressed retrieved set:
  best fixed: the compressed arm with the largest token saving whose accuracy is at least the uncompressed one's;
  oracle:     per query, the cheapest stored arm that is still right (the uncompressed arm when it is wrong) -- the
              bound Exp 48's per-query ILP could reach with these compressions, using the labels.
Savings are schema tokens relative to the uncompressed retrieved set (not to the 199-tool catalogue: retrieval itself
already saves about 95%). If the oracle barely beats the uncompressed retrieved set, Exp 48 stops here.

    python3 examples/exp48_bound.py  ->  runs/analysis/exp48_bound.csv
"""
import csv, json, re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "runs/baselines"
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")


def load(p):
    return {r["id"]: r for r in map(json.loads, open(p, encoding="utf-8"))}


out = []
for m in MODELS:
    d = B / m / "metatool"
    if not d.exists():
        continue
    none = load(d / "none.jsonl")
    T0 = sum(r["schema_tokens"] for r in none.values())
    files = {f.stem: f for f in d.glob("*.jsonl")}
    for base in sorted(k for k in files if re.fullmatch(r"(dense|bm25top)\d+", k)):
        arms = {k: load(f) for k, f in files.items() if k.startswith(base + "_")}
        if not arms:
            continue
        b = load(files[base])
        ids = sorted(set(b).intersection(*arms.values()))
        tb = sum(b[i]["schema_tokens"] for i in ids)
        acc_b = sum(bool(b[i]["selection"]) for i in ids) / len(ids)
        best = (0.0, "")
        for k, r in arms.items():
            acc = sum(bool(r[i]["selection"]) for i in ids) / len(ids)
            sv = 1 - sum(r[i]["schema_tokens"] for i in ids) / tb
            if acc >= acc_b - 1e-9 and sv > best[0]:
                best = (sv, k)
        tot = 0
        for i in ids:
            need = bool(b[i]["selection"])
            tot += min([b[i]["schema_tokens"]] + [r[i]["schema_tokens"] for r in arms.values() if bool(r[i]["selection"]) or not need])
        out.append({"model": m, "retrieved": base, "queries": len(ids), "acc_retrieved": round(acc_b, 4),
                    "retrieved_share_of_catalogue": round(tb / sum(none[i]["schema_tokens"] for i in ids), 4),
                    "arms": len(arms), "best_fixed_saving": round(best[0], 4), "best_fixed_arm": best[1],
                    "oracle_saving": round(1 - tot / tb, 4)})
with open(ROOT / "runs/analysis/exp48_bound.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out:
    print(r)
