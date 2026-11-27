"""ToolQA pilot (end-to-end agent, docs in examples/run_toolqa.py): success, failure mix and token savings by condition.

No model calls: reads runs_toolqa/baselines/<model>/toolqa_<A|B>/<condition>.jsonl and
runs_toolqa/catalogues/<model>/<A|B>.json. Per model x catalogue x condition: exact-match success, share of episodes
that called Finish, failure mix, share of steps with an unknown tool / invalid arguments / unparsable reply, schema
saving (tool block per prompt) and whole-episode prompt-token saving against `none`, and the paired change in success
against `none` (exact two-sided sign test on discordant questions, Holm within model x catalogue).

Gate for the full 800-question run: `none` success at least 20% for both models. Also reports the Exp 36 probe input
(optional arguments the model filled in `none` episodes); with fewer than MIN_FILLS the frozen rule keeps optional
properties (vgc_kind_b).

`--agent react` reads runs_toolqa/fewshot/ (the few-shot agent) and writes exp_toolqa_react.*. There the headline metric
is `match` (ToolQA's exact match, or a numerically equal answer); ToolQA's strict exact match is the `strict` column.
For the zero-shot pilot the headline stays the strict match, as first reported, and `match` is the extra column.
Also a per-domain table of `none`.

Writes runs/analysis/exp_toolqa.csv and exp_toolqa.md.

    python3 examples/exp_toolqa.py [--agent react]
"""
from __future__ import annotations

import csv
import json
from math import comb
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.exp36_probe_adapt import MIN_FILLS
from examples.toolqa_tools import exact_match

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs_toolqa"
OUT = ROOT / "runs/analysis"
GATE = 0.20


def sign_test(gained, lost):
    n, k = gained + lost, min(gained, lost)
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, worst = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = worst
    return out


def numeric(text):
    try:
        return float(str(text).strip().replace(",", "").replace("$", "").rstrip("%").strip())
    except ValueError:
        return None


def match(row):
    """examples/run_toolqa.py match, recomputed so that rows written before it existed have it."""
    if not row["finished"]:
        return False
    if exact_match(row["answer"], row["key"]):
        return True
    a, k = numeric(row["answer"]), numeric(row["key"])
    return a is not None and k is not None and abs(a - k) <= 1e-6 * max(1.0, abs(k))


def main():
    agent = "react" if "react" in sys.argv[1:] else "zero"
    source, name, head = ("fewshot", "exp_toolqa_react", "match") if agent == "react" else ("baselines", "exp_toolqa", "correct")
    other = "correct" if head == "match" else "match"
    rows, notes, domains = [], [], []
    for folder in sorted((RUNS / source).glob("*/toolqa_*")):
        model, catalogue = folder.parent.name, folder.name[-1]
        data = {f.stem: {r["id"]: r for r in map(json.loads, f.read_text(encoding="utf-8").splitlines())}
                for f in sorted(folder.glob("*.jsonl"))}
        if "none" not in data:
            continue
        for by_id in data.values():
            for r in by_id.values():
                r["match"] = match(r)
        by_domain = {}
        for r in data["none"].values():
            by_domain.setdefault(r["domain"], []).append(r[head])
        domains.append(f"| {model.split('_')[0]} | {catalogue} | " + " | ".join(
            f"{sum(v)}/{len(v)}" for _, v in sorted(by_domain.items())) + " |")
        domain_names = sorted(by_domain)
        tools = {t["name"]: t for t in json.loads(
            (RUNS / "catalogues" / model / f"{catalogue}.json").read_text(encoding="utf-8"))["conditions"]["none"]}
        fills = 0
        for r in data["none"].values():
            for call in r["calls"]:
                block = tools.get(call["name"], {}).get("parameters") or {}
                optional = set(block.get("properties") or {}) - set(block.get("required") or [])
                fills += len(optional & set(call["arguments"])) if isinstance(call["arguments"], dict) else 0
        notes.append(f"- {model} catalogue {catalogue}: {fills} optional-argument fills in the `none` episodes; "
                     + ("fewer than" if fills < MIN_FILLS else "at least") + f" MIN_FILLS={MIN_FILLS}.")
        base, group = data["none"], []
        for condition, by_id in data.items():
            ids = sorted(set(by_id) & set(base))
            n = len(ids)
            steps = sum(by_id[i]["steps"] for i in ids) or 1
            mean = lambda key, d=by_id: sum(d[i][key] for i in ids) / n
            gained = sum(by_id[i][head] and not base[i][head] for i in ids)
            lost = sum(base[i][head] and not by_id[i][head] for i in ids)
            failures = {}
            for i in ids:
                failures[by_id[i]["failure"] or "correct"] = failures.get(by_id[i]["failure"] or "correct", 0) + 1
            group.append({
                "model": model, "catalogue": catalogue, "condition": condition, "n": n,
                "success": round(mean(head), 4), "delta_vs_none": round(mean(head) - mean(head, base), 4),
                "other_metric": round(mean(other), 4),
                "gained": gained, "lost": lost, "p": sign_test(gained, lost),
                "finished": round(mean("finished"), 4),
                "step_cap": failures.get("step_cap", 0), "context_overflow": failures.get("context_overflow", 0),
                "model_error": failures.get("model_error", 0), "wrong_answer": failures.get("wrong_answer", 0),
                "unknown_tool_steps": round(sum(by_id[i]["unknown_tool"] for i in ids) / steps, 4),
                "invalid_argument_steps": round(sum(by_id[i]["invalid_arguments"] for i in ids) / steps, 4),
                "parse_error_steps": round(sum(by_id[i]["parse_errors"] for i in ids) / steps, 4),
                "mean_steps": round(mean("steps"), 2),
                "schema_saving": round(1 - mean("schema_tokens") / mean("schema_tokens", base), 4),
                "episode_prompt_saving": round(1 - mean("prompt_tokens_episode") / mean("prompt_tokens_episode", base), 4),
            })
        others = [g for g in group if g["condition"] != "none"]
        for g, p in zip(others, holm([g["p"] for g in others])):
            g["p_holm"] = round(p, 4)
        for g in group:
            g["p"] = round(g["p"], 4)
            g.setdefault("p_holm", "")
        rows += sorted(group, key=lambda g: (g["condition"] != "none", g["schema_saving"]))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    bases = [r for r in rows if r["condition"] == "none"]
    passed = {m: all(r["success"] >= GATE for r in bases if r["model"] == m) for m in {r["model"] for r in bases}}
    extra = "strict" if head == "match" else "match"
    lines = [f"# ToolQA, {'few-shot' if agent == 'react' else 'zero-shot'} agent: end to end with compressed tool catalogues", "",
             f"Success is `{'match (exact or numerically equal)' if head == 'match' else 'ToolQA exact match'}`; "
             f"the `{extra}` column is the other metric.", "",
             f"Gate (`none` success >= {GATE:.0%} on both catalogues, each model): "
             + "; ".join(f"{m} {'passes' if ok else 'fails'}" for m, ok in sorted(passed.items())) + ".", "",
             "| model | cat | condition | n | success | " + extra + " | Δ vs none | +/− | Holm p | finished | step cap | bad-arg steps | schema saving | episode prompt saving |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['model'].split('_')[0]} | {r['catalogue']} | {r['condition']} | {r['n']} | {r['success']:.3f} | {r['other_metric']:.3f} | "
                     f"{r['delta_vs_none']:+.3f} | {r['gained']}/{r['lost']} | {r['p_holm']} | {r['finished']:.2f} | "
                     f"{r['step_cap']} | {r['invalid_argument_steps']:.3f} | {r['schema_saving']:.1%} | "
                     f"{r['episode_prompt_saving']:.1%} |")
    lines += ["", "`none` by domain:", "", "| model | cat | " + " | ".join(domain_names) + " |",
              "|---|---|" + "---|" * len(domain_names), *domains]
    lines += ["", "Exp 36 probe input:", *notes, ""]
    (OUT / f"{name}.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
