"""Exp 37b (no GPU): is plain VGC, or the greedy rule, at the optimum of the rebuild-cover objective?

Objective: delete as many schema tokens as possible such that every deleted atom stays rebuildable (score >= tau)
from what is kept. Measured edges come from the committed Exp 33 rows: the first greedy step removes the tool's
top-scoring atom b and re-scores the rest, so an atom a with independent score >= tau that falls below tau
without b depends on b (edge b -> a). Only b's out-edges are measured, so this is a restricted graph; atoms whose
independent score is >= tau and that do not depend on b are treated as freely deletable, as plain VGC assumes.

Per tool and tau (only tools whose top atom passes tau):
  vgc:     plain VGC deletes every passing atom; it is infeasible when some dependent of b is deleted with b.
  greedy:  Exp 33's choice: delete b, keep its dependents (feasible).
  optimum: the better of "delete b, keep dependents" and "keep b, delete the dependents" (exact on this graph).
Reported: infeasible share of vgc, tools where greedy is below the optimum, and the token gap. Tokens: each model's
own tokenizer (tokenizer.json from the local HF cache, via the `tokenizers` package) on the atom's text (JSON text for non-string atoms). Score changes include regeneration and judge
variation (see exp37_dependencies.csv), so the edges are evidence, not ground truth.

    python examples/exp37_optimality.py   (needs the `tokenizers` package)  ->  runs/analysis/exp37_optimality.csv
"""
import csv, glob, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tokenizers import Tokenizer
from examples.score_vgc import atom_from
from vgc import HYPERPARAMETERS, ToolSchema
from vgc.judges import atom_value

MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0")
NAMES = {"qwen2.5_7b-instruct-q8_0": "qwen2.5:7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0": "llama3.1:8b-instruct-q8_0"}
out = []
for m in MODELS:
    repo = dict(HYPERPARAMETERS.count_tokenizers)[m.split("_")[0]].replace("/", "--")
    tok = Tokenizer.from_file(sorted(glob.glob(str(Path.home() / f".cache/huggingface/hub/models--{repo}/snapshots/*/tokenizer.json")))[-1])
    T = lambda v: len(tok.encode(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False), add_special_tokens=False).ids)
    rows = [json.loads(l) for f in sorted(glob.glob(str(ROOT / f"runs/vgc/{m}/greedy/bfcl.s*.jsonl"))) for l in open(f)]
    for tau in (0.95, 0.8, 0.5):
        n = infeasible = gap_tools = keepb = 0
        tok_vgc = tok_greedy = tok_opt = tok_lost = 0
        for r in rows:
            if not r["steps"] or r["steps"][0]["score"] < tau:
                continue
            s0 = r["steps"][0]; n += 1
            reduced = ToolSchema(s0["schema"]); tb = T(s0["value"])
            others = [(x, T(atom_value(reduced, atom_from(x["atom"])))) for x in s0["rescored"]
                      if x["before"] is not None and x["before"] >= tau]
            dep = [t for x, t in others if x["score"] < tau]
            free = sum(t for x, t in others if x["score"] >= tau)
            vgc = tb + free + sum(dep)
            greedy = tb + free
            alt = free + sum(dep)            # keep b, delete its dependents
            opt = max(greedy, alt)
            tok_vgc += vgc; tok_greedy += greedy; tok_opt += opt
            if dep:
                infeasible += 1; tok_lost += sum(dep)
            if opt > greedy:
                gap_tools += 1; keepb += 1
        out.append({"model": m, "tau": tau, "tools": n, "vgc_infeasible_tools": infeasible,
                    "vgc_infeasible_share": round(infeasible / max(1, n), 4),
                    "vgc_tokens_at_risk": tok_lost, "vgc_deleted_tokens": tok_vgc,
                    "greedy_deleted_tokens": tok_greedy, "optimum_deleted_tokens": tok_opt,
                    "tools_greedy_below_optimum": gap_tools,
                    "share_greedy_below_optimum": round(gap_tools / max(1, n), 4),
                    "optimum_gain_over_greedy": round(tok_opt / max(1, tok_greedy) - 1, 4)})
with open(ROOT / "runs/analysis/exp37_optimality.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out:
    print(r)
