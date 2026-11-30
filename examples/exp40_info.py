"""Exp 40 (AnalysisVGC 10c, Eq 6) with GPT-2 as a CPU proxy for the target model: how much information does a
compression remove, and does that predict the accuracy loss better than the share of tokens removed?

S(x) is GPT-2's total surprisal (bits) of a rendered schema x (its JSON, as ToolSchema.render gives it), starting from
<|endoftext|>. For an atom u of tool schema Σ, I(u) = S(Σ) - S(Σ \\ u): the bits u adds given the rest of the schema,
the chain-rule form of Eq 6 (I(u) = -Σ log p(t | Σ \\ u, preceding tokens of u)) without having to place u at the end.
For a compressed schema C of Σ the joint loss is L(C) = S(Σ) - S(C), which also covers methods that rewrite or
truncate text (first/last, LLMLingua-2, EASYTOOL) where no deleted atom set exists. Per model x dataset x condition,
L is summed over the tools of every task (as schema tokens are) and reported relative to S of the uncompressed
schemas: L_rel = share of the catalogue's bits removed.

Outputs (runs/analysis/):
  exp40_conditions.csv  model, dataset, condition, method, schema_saved, L_rel, acc_drop (points, main metric)
  exp40_cells.csv       per model x dataset: Spearman rho(L_rel, acc_drop) vs rho(saved, acc_drop) over all
                        conditions; per method with >= 3 operating points, rho(L_rel, saved)
  exp40_kinds.csv       per dataset x kind (every atom of the kind, as drop_<kind> removes them): bits, GPT-2 tokens, share of bits / share of tokens,
                        next to the Exp 38 accuracy cost per 10% saved
  exp40_atoms.csv       per BFCL/RoTBench atom of Exp 39: I(u), I per token, judge 1-score, harm, "pins a value"
  exp40_info.md         summary
Target-model log-probabilities (the real Eq 6) need one forward pass per model on a GPU; held.

    /scratch/sg129/venv-build/bin/python examples/exp40_info.py [--models ...] [--threads 6]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import ToolSchema, ToolSchemaAtomizer, shards
from vgc.baselines import apply_table, parse_condition
from vgc.benchmarks import load_tasks

ROOT = Path(__file__).resolve().parent.parent
DATA, RUNS, OUT = ROOT / "data", ROOT / "runs", ROOT / "runs/analysis"
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
SHORT = {"qwen2.5_7b-instruct-q8_0": "Qwen 7B", "llama3.1_8b-instruct-q8_0": "Llama 8B", "qwen2.5_14b-instruct-q8_0": "Qwen 14B",
         "qwen2.5_32b-instruct-q8_0": "Qwen 32B", "llama3.3_70b-instruct-q4_K_M": "Llama 70B"}
DATASETS = ("bfcl", "rotbench", "metatool")
SKIP = ("opaque", "opaque_scrub", "bm25top", "dense", "hist", "none")
GPT2, REV = "openai-community/gpt2", "607a30d783dfa663caf39e06633721c8d4cfcd7e"
CACHE = Path(os.environ.get("EXP40_CACHE", "/scratch/sg129/exp40_cache.jsonl"))


class Scorer:
    def __init__(self, threads):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.set_num_threads(threads)
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(GPT2, revision=REV)
        self.model = AutoModelForCausalLM.from_pretrained(GPT2, revision=REV).eval()
        self.cache = {}
        if CACHE.exists():
            for line in CACHE.open():
                try:
                    k, b, n = json.loads(line)
                    self.cache[k] = (b, n)
                except ValueError:
                    pass

    @staticmethod
    def key(text):
        return hashlib.sha1(text.encode("utf-8")).hexdigest()

    def score(self, texts, batch=16):
        """{text: (bits, tokens)}; computes only what the cache lacks."""
        torch = self.torch
        todo = sorted({t for t in texts if self.key(t) not in self.cache}, key=len)
        eos = self.tok.eos_token_id
        with CACHE.open("a") as out:
            for i in range(0, len(todo), batch):
                chunk = todo[i:i + batch]
                seqs = [[eos] + self.tok.encode(t) for t in chunk]
                # windows of at most 1024 tokens (each window restarts the context: a proxy)
                rows, owner = [], []
                for j, s in enumerate(seqs):
                    for a in range(0, max(len(s) - 1, 1), 1023):
                        rows.append(s[a:a + 1024]); owner.append(j)
                bits = [0.0] * len(chunk)
                b = 0
                while b < len(rows):   # batches of at most ~4,096 tokens: logits are 50k wide (memory cap 27 GB)
                    e = b + 1
                    while e < len(rows) and (e - b + 1) * max(len(r) for r in rows[b:e + 1]) <= 4096:
                        e += 1
                    rb = rows[b:e]
                    width = max(len(r) for r in rb)
                    ids = torch.full((len(rb), width), eos)
                    mask = torch.zeros((len(rb), width), dtype=torch.long)
                    for r, row in enumerate(rb):
                        ids[r, :len(row)] = torch.tensor(row); mask[r, :len(row)] = 1
                    with torch.no_grad():
                        logits = self.model(input_ids=ids, attention_mask=mask).logits[:, :-1]
                        nll = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), ids[:, 1:].reshape(-1),
                                                                reduction="none").view(len(rb), -1) * mask[:, 1:]
                        del logits
                    for r, v in enumerate((nll.sum(-1) / math.log(2)).tolist()):
                        bits[owner[b + r]] += v
                    b = e
                for t, s, v in zip(chunk, seqs, bits):
                    self.cache[self.key(t)] = (v, len(s) - 1)
                    out.write(json.dumps([self.key(t), v, len(s) - 1]) + "\n")
                if (i // batch) % 50 == 0:
                    out.flush()
                    print(f"  scored {min(i + batch, len(todo))}/{len(todo)}", flush=True)
        return {t: self.cache[self.key(t)] for t in texts}


def render(tool):
    return ToolSchema(tool).render()


def spearman(x, y):
    if len(x) < 3:
        return None
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx)); sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return sxy / (sx * sy) if sx and sy else None


def fit(x, y):
    """slope, intercept, R^2 of y on x."""
    n = len(x); mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x); sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    slope = sxy / sxx; icp = my - slope * mx
    ss = sum((b - my) ** 2 for b in y); res = sum((b - icp - slope * a) ** 2 for a, b in zip(x, y))
    return slope, icp, 1 - res / ss


def load_table(model):
    table = json.loads((DATA / "baselines/compressed_text.json").read_text(encoding="utf-8"))
    extra = RUNS / "text_baselines/compressed_text_extra.json"
    if extra.exists():
        table.update(json.loads(extra.read_text(encoding="utf-8")))
    v = RUNS / "vgc" / model
    table.update(json.loads((v / "compressed_tools.json").read_text(encoding="utf-8")))
    table.update(shards.load(v, "compressed_tools_extra"))
    return table


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=list(MODELS))
    ap.add_argument("--datasets", nargs="+", default=list(DATASETS))
    ap.add_argument("--threads", type=int, default=6)
    args = ap.parse_args(argv)
    scorer = Scorer(args.threads)
    atomizer = ToolSchemaAtomizer()
    summary = list(csv.DictReader(open(RUNS / "baselines/summary.csv")))
    tasks = {d: load_tasks(d, DATA) for d in args.datasets}
    weight = {d: defaultdict(int) for d in args.datasets}   # fingerprint -> number of tasks that show the tool
    tools = {}
    for d, ts in tasks.items():
        for t in ts:
            for tool in t.tools:
                fp = ToolSchema(tool).fingerprint(); weight[d][fp] += 1; tools[fp] = tool

    # ---- per-atom I(u): coarsest-level and all atoms, model-independent
    print("atoms ...", flush=True)
    atom_rows, texts = [], set()
    for d in args.datasets:
        for fp in weight[d]:
            tool = tools[fp]; sch = ToolSchema(tool); full = render(tool); texts.add(full)
            for a in atomizer.atomize(sch):
                rest = atomizer.delete(sch, [a]).to_dict(); texts.add(render(rest))
                atom_rows.append((d, fp, a, full, render(rest)))
    sc = scorer.score(list(texts))
    kinds = defaultdict(lambda: [0.0, 0, 0.0])   # (dataset, kind) -> bits, tokens, (coarsest only)
    totals = defaultdict(lambda: [0.0, 0])
    per_atom = {}
    for d, fp, a, full, rest in atom_rows:
        bits = sc[full][0] - sc[rest][0]; toks = sc[full][1] - sc[rest][1]
        per_atom[(tools[fp]["name"], "/".join(map(str, a.path)), d)] = (bits, toks, a.kind)
        if not a.kind.endswith("_sentence") and a.kind != "enum_value":   # as drop_<kind> removes them
            k = kinds[(d, a.kind)]; k[0] += bits * weight[d][fp]; k[1] += toks * weight[d][fp]
    for d in args.datasets:
        for fp, w in weight[d].items():
            s = sc[render(tools[fp])]; totals[d][0] += s[0] * w; totals[d][1] += s[1] * w

    # ---- per condition
    cond_rows = []
    for m in args.models:
        print(f"conditions for {m} ...", flush=True)
        table = load_table(m)
        for d in args.datasets:
            rows = {r["condition"]: r for r in summary if r["model"] == m and r["dataset"] == d}
            if "none" not in rows:
                continue
            want = {}
            for c, r in rows.items():
                if parse_condition(c)[0] in SKIP or any(c.startswith(p + "_") for p in ("hist", "opaque")):
                    continue
                try:
                    comp = {fp: render(apply_table(tools[fp], c, table)) for fp in weight[d]}
                except Exception:
                    continue
                want[c] = comp
            sc = scorer.score([t for comp in want.values() for t in comp.values()])
            full = {fp: scorer.cache[scorer.key(render(tools[fp]))] for fp in weight[d]}
            tot = sum(full[fp][0] * w for fp, w in weight[d].items())
            for c, comp in want.items():
                lost = sum((full[fp][0] - sc[comp[fp]][0]) * w for fp, w in weight[d].items())
                r = rows[c]
                cond_rows.append({"model": m, "dataset": d, "condition": c, "method": r["method"],
                                  "schema_saved": round(float(r["schema_saved"]), 4), "L_rel": round(lost / tot, 4),
                                  "acc_drop": round(-100 * float(r["delta_main"]), 2)})
    OUT.mkdir(exist_ok=True)
    with open(OUT / "exp40_conditions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cond_rows[0])); w.writeheader(); w.writerows(cond_rows)

    # ---- cells
    cells, pooled = [], defaultdict(list)
    for m in args.models:
        for d in args.datasets:
            rs = [r for r in cond_rows if r["model"] == m and r["dataset"] == d and r["method"] != "easytool"]
            if len(rs) < 4:
                continue
            L = [r["L_rel"] for r in rs]; S = [r["schema_saved"] for r in rs]; A = [r["acc_drop"] for r in rs]
            row = {"model": SHORT[m], "dataset": d, "n_conditions": len(rs),
                   "rho_L_saved": round(spearman(L, S), 3), "rho_L_drop": round(spearman(L, A), 3),
                   "rho_saved_drop": round(spearman(S, A), 3)}
            by = defaultdict(list)
            for r in rs:
                by[r["method"]].append(r)
            per = {k: spearman([r["L_rel"] for r in v], [r["schema_saved"] for r in v]) for k, v in by.items() if len(v) >= 3}
            row["methods_rho_L_saved"] = "; ".join(f"{k} {v:.2f}" for k, v in sorted(per.items()) if v is not None)
            cells.append(row)
            pooled[d] += rs
    with open(OUT / "exp40_cells.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cells[0])); w.writeheader(); w.writerows(cells)

    # ---- kinds
    cost = {}
    p38 = OUT / "exp38_kind_cost.csv"
    if p38.exists():
        for r in csv.DictReader(open(p38)):
            cost.setdefault((r["dataset"], r["kind"]), []).append(float(r["points_per_10pct_saved"]))
    kind_rows = []
    for (d, k), (b, t, _) in sorted(kinds.items()):
        if t <= 0:
            continue
        share_b, share_t = b / totals[d][0], t / totals[d][1]
        c = cost.get((d, k))
        kind_rows.append({"dataset": d, "kind": k, "bits_share": round(share_b, 4), "token_share": round(share_t, 4),
                          "bits_per_token": round(b / t, 3), "density_vs_schema": round(share_b / share_t, 3) if share_t else "",
                          "exp38_points_per_10pct_saved_mean": round(sum(c) / len(c), 2) if c else ""})
    with open(OUT / "exp40_kinds.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(kind_rows[0])); w.writeheader(); w.writerows(kind_rows)

    # ---- atoms of Exp 39 (per-atom harm)
    atoms_out = []
    p39 = OUT / "exp39_atoms.csv"
    for r in csv.DictReader(open(p39)):
        key = (r["tool"], r["path"], r["dataset"])
        if key not in per_atom or r["harm"] == "":
            continue
        bits, toks, _ = per_atom[key]
        atoms_out.append({"model": r["model"], "dataset": r["dataset"], "tool": r["tool"], "kind": r["kind"], "path": r["path"],
                          "I_bits": round(bits, 2), "tokens": toks, "I_per_token": round(bits / toks, 3) if toks > 0 else "",
                          "judge_1_minus_score": round(1 - float(r["score"]), 3) if r["score"] != "" else "",
                          "harm": float(r["harm"]), "pins_value": r["constrains"]})
    with open(OUT / "exp40_atoms.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(atoms_out[0])); w.writeheader(); w.writerows(atoms_out)

    # ---- summary
    lines = ["# Exp 40: information loss (GPT-2 proxy, CPU)", "",
             "L_rel = share of the catalogue's GPT-2 bits a compression removes (S(full) - S(compressed), summed over every task's tools).", "",
             "## Does L beat tokens as the x-axis? (Spearman over all stored conditions of a cell)", "",
             "| model | dataset | n | rho(L, % saved) | rho(L, acc drop) | rho(% saved, acc drop) |", "|---|---|---|---|---|---|"]
    for r in cells:
        lines.append(f"| {r['model']} | {r['dataset']} | {r['n_conditions']} | {r['rho_L_saved']} | {r['rho_L_drop']} | {r['rho_saved_drop']} |")
    lines += ["", "## Pooled fit of accuracy drop (points) per dataset", "", "| dataset | slope per 10% L | R^2 (L) | slope per 10% saved | R^2 (saved) |", "|---|---|---|---|---|"]
    for d, rs in pooled.items():
        L = [r["L_rel"] for r in rs]; S = [r["schema_saved"] for r in rs]; A = [r["acc_drop"] for r in rs]
        a, _, r2a = fit(L, A); b, _, r2b = fit(S, A)
        lines.append(f"| {d} | {a / 10:.2f} | {r2a:.3f} | {b / 10:.2f} | {r2b:.3f} |")
    lines += ["", "## Per atom (Exp 39 atoms): what predicts harm?", "", "| model | dataset | n | rho(I, harm) | rho(I/token, harm) | rho(judge 1-score, harm) |", "|---|---|---|---|---|---|"]
    for m in sorted({r["model"] for r in atoms_out}):
        for d in sorted({r["dataset"] for r in atoms_out}):
            rs = [r for r in atoms_out if r["model"] == m and r["dataset"] == d and r["judge_1_minus_score"] != "" and r["I_per_token"] != ""]
            if len(rs) < 10:
                continue
            h = [r["harm"] for r in rs]
            lines.append(f"| {m} | {d} | {len(rs)} | {spearman([r['I_bits'] for r in rs], h):.3f} | "
                         f"{spearman([r['I_per_token'] for r in rs], h):.3f} | {spearman([r['judge_1_minus_score'] for r in rs], h):.3f} |")
    lines += ["", "## By kind (every atom of the kind, as drop_<kind> removes them)", "", "| dataset | kind | share of bits | share of tokens | bits/token | density | Exp 38 pts per 10% saved |", "|---|---|---|---|---|---|---|"]
    for r in kind_rows:
        lines.append(f"| {r['dataset']} | {r['kind']} | {r['bits_share']} | {r['token_share']} | {r['bits_per_token']} | {r['density_vs_schema']} | {r['exp38_points_per_10pct_saved_mean']} |")
    (OUT / "exp40_info.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
