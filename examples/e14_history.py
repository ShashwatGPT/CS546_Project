"""E14: hist_<v>@τ against <v>@τ on the RoTBench tasks that have a conversation history (70 clean, 490 noisy), content filling (cf).
Exact two-sided sign test on discordant pairs; Holm per model over its 12 cells (2 datasets x 2 variants x 3 τ).
Reproduces the 7B/8B numbers reported earlier (Qwen clean τ 0.5 +.086, p .07; noisy text-only τ 0.8 +.035, Holm .018).

    python3 examples/e14_history.py   ->  runs/analysis/e14_history_all.csv
"""
import csv, json, sys
from math import comb
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "runs/baselines"
sys.path.insert(0, str(ROOT))
from vgc.benchmarks import load_tasks
HIST = {d: {x.id for x in load_tasks(d, ROOT / "data") if x.history} for d in ("rotbench", "rotbench_noisy")}
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0", "qwen2.5_32b-instruct-q8_0",
          "llama3.3_70b-instruct-q4_K_M")
OUT = ROOT / "runs/analysis/e14_history_all.csv"
def load(m, d, c):
    p = R / m / d / f"{c}.jsonl"
    return {r["id"]: r for r in map(json.loads, p.read_text().splitlines())} if p.exists() else None
def p2(b, c):
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0] * len(ps); run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1, (len(ps) - rank) * ps[i])); out[i] = run
    return out
rows = []
for m in MODELS:
    fam = []
    for d in ("rotbench", "rotbench_noisy"):
        for v in ("vgc", "vgc_text"):
            for t in ("0.95", "0.8", "0.5"):
                base, hist = load(m, d, f"{v}@{t}"), load(m, d, f"hist_{v}@{t}")
                if base is None or hist is None:
                    print("missing", m, d, v, t); continue
                ids = [i for i in base if i in hist and i in HIST[d]]
                g = sum(bool(hist[i]["cf"]) and not bool(base[i]["cf"]) for i in ids)
                l = sum(bool(base[i]["cf"]) and not bool(hist[i]["cf"]) for i in ids)
                fam.append({"model": m, "dataset": d, "variant": v, "tau": t, "n": len(ids), "changed": sum(hist[i]["schema_tokens"] != base[i]["schema_tokens"] for i in ids),
                            "saving_base": round(1 - sum(base[i]["schema_tokens"] for i in ids) / sum(load(m, d, "none")[i]["schema_tokens"] for i in ids), 4),
                            "saving_hist": round(1 - sum(hist[i]["schema_tokens"] for i in ids) / sum(load(m, d, "none")[i]["schema_tokens"] for i in ids), 4),
                            "acc_base": round(sum(bool(base[i]["cf"]) for i in ids) / max(1, len(ids)), 4),
                            "acc_hist": round(sum(bool(hist[i]["cf"]) for i in ids) / max(1, len(ids)), 4),
                            "diff": round((g - l) / max(1, len(ids)), 4), "gained": g, "lost": l, "p": round(p2(g, l), 4)})
    for r, q in zip(fam, holm([r["p"] for r in fam])):
        r["p_holm"] = round(q, 4)
    rows += fam
for r in rows:
    print(r["model"][:10], r["dataset"], r["variant"], r["tau"], "n", r["n"], "diff %+.3f" % r["diff"], f"{r['gained']}/{r['lost']}", "p", r["p"], "holm", r["p_holm"])
if OUT:
    with open(OUT, "w", newline="") as s:
        w = csv.DictWriter(s, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
