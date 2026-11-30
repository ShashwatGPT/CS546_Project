"""Exp 43 step 0 (2026-11-30, no model calls): on MetaTool, how much description text do neighbouring tools share,
and does VGC delete the text that tells a tool apart?

Neighbours: for each of the 199 tools, the 5 most similar tools by TF-IDF cosine of their descriptions (a lexical
stand-in for the E22 dense retriever). Per description atom (the whole description, or one sentence of it), the
distinctiveness d = 1 - the largest TF-IDF cosine between it and any sentence of a neighbour; "shared" when d < 0.5.
Then, per model, with the cached rebuild scores (runs/vgc/<model>/scores.jsonl):
  - mean d of the atoms vgc@0.8 deletes (score >= 0.8) against those it keeps;
  - per query, the gold tool's deleted distinctiveness (the largest d among its deleted atoms), compared between the
    queries vgc@0.8 loses (right with none, wrong with vgc@0.8) and those it keeps right.
If VGC deletes distinguishing text and the lost queries are where it did, a separation term (Exp 43's niceness) has
something to fix. Needs scikit-learn.

    python3 examples/exp43_step0.py  ->  runs/analysis/exp43_step0.csv
"""
import csv, json, re, sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from examples.score_vgc import atom_from, read_lines
from vgc import ToolSchema
from vgc.benchmarks import load_tasks
from vgc.judges import atom_value

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
K, TAU, SHARED = 5, 0.8, 0.5


def sentences(t):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", t or "") if x.strip()]


def load(p):
    return {r["id"]: r for r in map(json.loads, open(p, encoding="utf-8"))}


tasks = load_tasks("metatool", ROOT / "data")
tools = {t["name"]: t for t in tasks[0].tools}
names = sorted(tools)
desc = [tools[n].get("description", "") for n in names]
vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1).fit(desc + [s for d in desc for s in sentences(d)])
D = vec.transform(desc)
sim = cosine_similarity(D)
np.fill_diagonal(sim, -1)
nbrs = {n: [names[j] for j in np.argsort(-sim[i])[:K]] for i, n in enumerate(names)}
sent_vec = {n: vec.transform(sentences(tools[n].get("description", "")) or [""]) for n in names}


def distinct(text, n):
    v = vec.transform([text])
    best = max(float(cosine_similarity(v, sent_vec[m]).max()) for m in nbrs[n])
    return 1 - best


out = []
# catalogue-level: share of description characters that are shared with neighbours
tot = shared = 0
for n in names:
    for s in sentences(tools[n].get("description", "")):
        tot += len(s)
        shared += len(s) * (distinct(s, n) < SHARED)
out.append({"model": "all", "metric": "share_of_description_chars_shared_with_top5_neighbours", "value": round(shared / max(1, tot), 4),
            "n": len(names)})
for m in MODELS:
    sp = ROOT / f"runs/vgc/{m}/scores.jsonl"
    if not sp.exists():
        continue
    fp2name = {ToolSchema(tools[n]).fingerprint(): n for n in names}
    atoms = []   # (tool, score, distinctiveness)
    for r in read_lines(sp):
        n = fp2name.get(r["fingerprint"])
        if not n:
            continue
        sch = ToolSchema(tools[n])
        for s in r["scores"]:
            a = atom_from(s["atom"])
            if a.kind not in ("description", "description_sentence"):
                continue
            txt = atom_value(sch, a)
            if isinstance(txt, str) and txt.strip():
                atoms.append((n, s["score"], distinct(txt, n)))
    dele = [d for _, sc, d in atoms if sc >= TAU]
    keep = [d for _, sc, d in atoms if sc < TAU]
    out.append({"model": m, "metric": "mean_distinctiveness_deleted_by_vgc@0.8", "value": round(float(np.mean(dele)), 4) if dele else "", "n": len(dele)})
    out.append({"model": m, "metric": "mean_distinctiveness_kept_by_vgc@0.8", "value": round(float(np.mean(keep)), 4) if keep else "", "n": len(keep)})
    out.append({"model": m, "metric": "share_of_deleted_atoms_that_are_distinguishing", "value": round(float(np.mean([d >= SHARED for d in dele])), 4) if dele else "", "n": len(dele)})
    # per query
    b = ROOT / f"runs/baselines/{m}/metatool"
    if (b / "none.jsonl").exists() and (b / "vgc@0.8.jsonl").exists():
        none, vg = load(b / "none.jsonl"), load(b / "vgc@0.8.jsonl")
        dmax = {}
        for n, sc, d in atoms:
            if sc >= TAU:
                dmax[n] = max(dmax.get(n, 0.0), d)
        lost, kept = [], []
        for t in tasks:
            if t.id in none and t.id in vg and bool(none[t.id]["selection"]):
                g = t.gold if isinstance(t.gold, str) else (t.gold[0] if t.gold else None)
                (lost if not bool(vg[t.id]["selection"]) else kept).append(dmax.get(g, 0.0))
        out.append({"model": m, "metric": "gold_tool_deleted_distinctiveness_lost_queries", "value": round(float(np.mean(lost)), 4) if lost else "", "n": len(lost)})
        out.append({"model": m, "metric": "gold_tool_deleted_distinctiveness_kept_queries", "value": round(float(np.mean(kept)), 4) if kept else "", "n": len(kept)})
with open(ROOT / "runs/analysis/exp43_step0.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["model", "metric", "value", "n"]); w.writeheader(); w.writerows(out)
for r in out:
    print(r)
