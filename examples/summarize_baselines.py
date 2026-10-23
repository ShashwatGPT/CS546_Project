"""Summarize runs/baselines into accuracy, compression and cost tables (summary.md, summary.csv, summary.json).

Per (model, dataset, condition): each metric with a 95% bootstrap interval; schema tokens and the share saved against
no compression; the share of replies that parsed, named a tool that was not offered, or hit the token limit; latency
and throughput; and, for the dataset's main metric, the paired change against no compression with the tasks gained and
lost and an exact McNemar p-value. Standard library only.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import fmean, median
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import stats
from vgc.baselines import conditions, parse_condition, vgc_conditions
from vgc.benchmarks import DATASETS, METRICS, load_tasks, score

ROOT = Path(__file__).resolve().parent.parent
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf"}


def load(folder: Path):
    """{model: {dataset: {condition: rows}}} for every finished file."""
    runs = defaultdict(lambda: defaultdict(dict))
    for path in sorted(folder.glob("*/*/*.jsonl")):
        model, dataset = path.parent.parent.name, path.parent.name
        runs[model][dataset][path.stem] = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return runs


def percentile(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(q * len(values)))]


def summarize(model, dataset, condition, rows, baseline):
    method, ratio = parse_condition(condition)
    row = {"model": model, "dataset": dataset, "condition": condition, "method": method, "kept_ratio": ratio,
           "n": len(rows)}
    for metric in METRICS[dataset]:
        values = [float(r[metric]) for r in rows]
        lo, hi = stats.bootstrap_ci(values)
        row[metric], row[f"{metric}_lo"], row[f"{metric}_hi"] = fmean(values), lo, hi
    base_tokens = sum(r["schema_tokens"] for r in baseline)
    row["schema_tokens"] = fmean(r["schema_tokens"] for r in rows)
    row["schema_saved"] = 1 - sum(r["schema_tokens"] for r in rows) / base_tokens
    row["prompt_tokens"] = fmean(r["prompt_tokens"] for r in rows)
    row["prompt_saved"] = 1 - sum(r["prompt_tokens"] for r in rows) / sum(r["prompt_tokens"] for r in baseline)
    row["parsed"] = fmean(float(r["parsed"]) for r in rows)
    row["hallucinated"] = fmean(float(r["hallucinated"]) for r in rows)
    row["truncated"] = fmean(float(r["status"] == "truncated") for r in rows)
    row["errors"] = sum(r["error"] is not None for r in rows)
    row["latency_p50_s"] = median(r["wall_s"] for r in rows)
    row["latency_p95_s"] = percentile([r["wall_s"] for r in rows], 0.95)
    evals = [(r["completion_tokens"], r["eval_duration_ms"]) for r in rows if r.get("eval_duration_ms")]
    row["gen_tok_per_s"] = sum(t for t, _ in evals) / (sum(ms for _, ms in evals) / 1000) if evals else None
    row["completion_tokens"] = fmean(r["completion_tokens"] or 0 for r in rows)
    main = MAIN[dataset]
    before = {r["id"]: r[main] for r in baseline}
    gained = sum(1 for r in rows if r[main] and not before[r["id"]])
    lost = sum(1 for r in rows if not r[main] and before[r["id"]])
    row["delta_main"] = row[main] - fmean(float(v) for v in before.values())
    row["gained"], row["lost"], row["mcnemar_p"] = gained, lost, stats.mcnemar(gained, lost)
    return row


def headline(rows):
    """Main metric and schema saving per (model, condition), one column pair per dataset."""
    table = defaultdict(dict)
    for r in rows:
        cell = table[(r["model"], r["condition"])]
        cell[f"{r['dataset']}"] = f"{r[MAIN[r['dataset']]]:.3f} ({r['delta_main']:+.3f})"
        cell[f"{r['dataset']}_saved"] = f"{r['schema_saved']:.0%}"
    order = {c: i for i, c in enumerate(conditions() + vgc_conditions())}
    out = []
    for (model, condition), cell in sorted(table.items(), key=lambda kv: (kv[0][0], order.get(kv[0][1], 99))):
        out.append({"model": model, "condition": condition,
                    **{k: cell.get(k, "") for d in DATASETS for k in (d, f"{d}_saved")}})
    return out


def categories(runs):
    """Main metric per benchmark category (BFCL simple/multiple, RoTBench scenario), for no compression only."""
    out = []
    for model, datasets in runs.items():
        for dataset, conds in datasets.items():
            groups = defaultdict(list)
            for r in conds.get("none", []):
                groups[r["category"]].append(float(r[MAIN[dataset]]))
            out += [{"model": model, "dataset": dataset, "category": c, "n": len(v), "metric": MAIN[dataset],
                     "accuracy": fmean(v)} for c, v in sorted(groups.items())]
    return out


def iso_accuracy(rows, max_drop: float = 0.01, alpha: float = 0.05):
    """Per (model, dataset, method): the largest schema saving whose main metric is not significantly below `none`.

    A condition qualifies when its drop is at most `max_drop` or the paired McNemar test does not reject at `alpha`;
    the strict variant requires both. This is the baseline side of "token savings at a fixed accuracy" (RQ3).
    """
    out = []
    keys = sorted({(r["model"], r["dataset"], r["method"]) for r in rows if r["method"] not in {"none", "no_desc"}})
    for model, dataset, method in keys:
        group = [r for r in rows if (r["model"], r["dataset"], r["method"]) == (model, dataset, method)]
        best = lambda ok: max((r for r in group if ok(r)), key=lambda r: r["schema_saved"], default=None)
        loose = best(lambda r: r["delta_main"] >= -max_drop or r["mcnemar_p"] >= alpha)
        strict = best(lambda r: r["delta_main"] >= -max_drop and r["mcnemar_p"] >= alpha)
        out.append({"model": model, "dataset": dataset, "method": method,
                    "max_saved_no_sig_loss": f"{loose['schema_saved']:.0%} ({loose['condition']})" if loose else "none",
                    "max_saved_within_1pt": f"{strict['schema_saved']:.0%} ({strict['condition']})" if strict else "none"})
    return out


def bfcl_errors(runs):
    """BFCL failures by kind per (model, condition), re-scored from the stored replies with the current scorer."""
    tasks = {t.id: t for t in load_tasks("bfcl", ROOT / "data")}
    kinds = ("wrong_function", "call_count", "unexpected_param", "missing_param", "wrong_value", "unparsed")
    order = {c: i for i, c in enumerate(conditions() + vgc_conditions())}
    out = []
    for model, datasets in sorted(runs.items()):
        for condition, rows in sorted(datasets.get("bfcl", {}).items(), key=lambda kv: order.get(kv[0], 99)):
            errors = [score(tasks[r["id"]], r["reply"])["arg_error"] for r in rows]
            out.append({"model": model, "condition": condition, "failures": sum(e is not None for e in errors),
                        **{k: errors.count(k) for k in kinds}})
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=ROOT / "runs/baselines")
    args = parser.parse_args(argv)
    runs = load(args.runs)
    order = {c: i for i, c in enumerate(conditions() + vgc_conditions())}
    rows = []
    for model in sorted(runs):
        for dataset in DATASETS:
            conds = runs[model].get(dataset, {})
            if "none" not in conds:
                continue
            for condition in sorted(conds, key=lambda c: order.get(c, 99)):
                if len(conds[condition]) == len(conds["none"]):
                    rows.append(summarize(model, dataset, condition, conds[condition], conds["none"]))
    if not rows:
        raise SystemExit(f"no finished runs under {args.runs}")
    stats.to_csv(rows, str(args.runs / "summary.csv"))
    (args.runs / "summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    detail_cols = ["condition", "n", "schema_tokens", "schema_saved", "parsed", "hallucinated", "truncated",
                   "latency_p50_s", "latency_p95_s", "gen_tok_per_s", "delta_main", "gained", "lost", "mcnemar_p"]
    parts = ["# Baseline results", "",
             "Main metric per dataset (change against no compression) and the share of schema tokens saved. "
             "MetaTool: selection accuracy; BFCL: argument (AST) accuracy; RoTBench: content filling (CF).", "",
             stats.to_markdown(headline(rows)), ""]
    parts += ["## Savings at no significant accuracy loss", "",
              "Largest schema-token saving per method whose main metric is not significantly below no compression "
              "(paired McNemar p ≥ 0.05, or a drop of at most 0.01), and the stricter version requiring both.", "",
              stats.to_markdown(iso_accuracy(rows)), ""]
    for model in sorted(runs):
        for dataset in DATASETS:
            subset = [r for r in rows if r["model"] == model and r["dataset"] == dataset]
            if not subset:
                continue
            metric_cols = [{m: f"{r[m]:.3f} [{r[m + '_lo']:.3f}, {r[m + '_hi']:.3f}]" for m in METRICS[dataset]} for r in subset]
            table = [{"condition": r["condition"], **mc, **{c: r[c] for c in detail_cols[1:]}} for r, mc in zip(subset, metric_cols)]
            parts += [f"## {model} · {dataset}", "", stats.to_markdown(table), ""]
    parts += ["## Main metric by category (no compression)", "", stats.to_markdown(categories(runs)), ""]
    if any("bfcl" in d for d in runs.values()):
        parts += ["## BFCL failures by kind", "",
                  "Checked in order: wrong function, wrong number of calls, an unexpected parameter, a missing "
                  "required parameter, a wrong value.", "", stats.to_markdown(bfcl_errors(runs)), ""]
    (args.runs / "summary.md").write_text("\n".join(parts), encoding="utf-8")
    print(stats.to_markdown(headline(rows)))
    print(f"Wrote {args.runs / 'summary.md'}, summary.csv and summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
