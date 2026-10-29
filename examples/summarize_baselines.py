"""Summarize runs/baselines into accuracy, compression and cost tables (summary.md, summary.csv, summary.json).

Per (model, dataset, condition): each metric with a 95% bootstrap interval; schema tokens and the share saved against
no compression; the share of replies that parsed, named a tool that was not offered, or hit the token limit, and the
number Ollama aborted because the model repeated itself (`repeat_aborted`, kept and scored wrong); latency
and throughput; and, for the dataset's main metric, the paired change against no compression with the tasks gained and
lost, its paired 95% bootstrap interval and an exact McNemar p-value. Also the RQ1 per-kind ablations (`drop_<kind>`)
beside the judge's fidelity for that kind, and for RQ2 accuracy at matched savings, Pareto membership and monotonicity.
Standard library only.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import json
import os
from pathlib import Path
from statistics import fmean, median
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import stats
from vgc.baselines import conditions, drop_conditions, parse_condition, vgc_conditions
from vgc.benchmarks import DATASETS, METRICS, load_tasks, score

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")  # results root; another setting writes its own (e.g. runs_campuscluster)
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
REPEAT_ABORTED = "token repeat limit reached"
BASELINES = ("first", "last", "llmlingua2")
VGC = ("vgc", "vgc_text")
ORDER = {c: i for i, c in enumerate(conditions() + vgc_conditions() + drop_conditions())}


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
    # replies Ollama aborted because the model repeated itself (in the error since f7003a1): kept, scored wrong
    row["repeat_aborted"] = sum(REPEAT_ABORTED in (r["error"] or "") for r in rows)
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
    row["delta_lo"], row["delta_hi"] = stats.paired_delta_ci([float(r[main]) for r in rows],
                                                             [float(before[r["id"]]) for r in rows])
    row["gained"], row["lost"], row["mcnemar_p"] = gained, lost, stats.mcnemar(gained, lost)
    return row


def headline(rows):
    """Main metric and schema saving per (model, condition), one column pair per dataset."""
    table = defaultdict(dict)
    for r in rows:
        cell = table[(r["model"], r["condition"])]
        cell[f"{r['dataset']}"] = f"{r[MAIN[r['dataset']]]:.3f} ({r['delta_main']:+.3f})"
        cell[f"{r['dataset']}_saved"] = f"{r['schema_saved']:.0%}"
    order = ORDER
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
    keys = sorted({(r["model"], r["dataset"], r["method"]) for r in rows if r["method"] in BASELINES + VGC})
    for model, dataset, method in keys:
        group = [r for r in rows if (r["model"], r["dataset"], r["method"]) == (model, dataset, method)]
        best = lambda ok: max((r for r in group if ok(r)), key=lambda r: r["schema_saved"], default=None)
        loose = best(lambda r: r["delta_main"] >= -max_drop or r["mcnemar_p"] >= alpha)
        strict = best(lambda r: r["delta_main"] >= -max_drop and r["mcnemar_p"] >= alpha)
        out.append({"model": model, "dataset": dataset, "method": method,
                    "max_saved_no_sig_loss": f"{loose['schema_saved']:.0%} ({loose['condition']})" if loose else "none",
                    "max_saved_within_1pt": f"{strict['schema_saved']:.0%} ({strict['condition']})" if strict else "none"})
    return out


def ablations(rows, vgc_runs: Path):
    """RQ1 with accuracy: each `drop_<kind>` against no compression, beside the judge's fidelity scores for that kind.

    A kind is accuracy-redundant when the paired 95% interval of its change includes 0. ρ over kinds compares the
    judge's mean fidelity with the change in accuracy (few kinds per dataset, so descriptive only).
    """
    out, corr = [], []
    for model, dataset in sorted({(r["model"], r["dataset"]) for r in rows if r["method"] == "drop"}):
        path = vgc_runs / model / f"atom_kinds_{dataset}.csv"
        judged = {k["kind"]: k for k in csv.DictReader(path.open())} if path.exists() else {}
        group = []
        for r in (r for r in rows if (r["model"], r["dataset"], r["method"]) == (model, dataset, "drop")):
            kind = r["condition"][len("drop_"):]
            j = judged.get(kind)
            group.append({"model": model, "dataset": dataset, "kind": kind, "atoms": int(j["n"]) if j else 0,
                          "judge_mean": float(j["mean"]) if j else None,
                          "judge_pass@0.8": float(j["pass@0.8"]) if j else None,
                          "schema_saved": r["schema_saved"], "delta": r["delta_main"],
                          "delta_ci": f"[{r['delta_lo']:+.3f}, {r['delta_hi']:+.3f}]", "lost": r["lost"],
                          "gained": r["gained"], "mcnemar_p": r["mcnemar_p"],
                          "accuracy_redundant": "yes" if r["delta_lo"] <= 0 <= r["delta_hi"] else "no"})
        out += group
        scored = [g for g in group if g["judge_mean"] is not None]
        if len(scored) >= 3:
            corr.append({"model": model, "dataset": dataset, "kinds": len(scored),
                         "spearman_judge_mean_vs_delta": stats.spearman([g["judge_mean"] for g in scored],
                                                                        [g["delta"] for g in scored])})
    return out, corr


def matched_savings(rows):
    """RQ2: each VGC point against every baseline interpolated at the same schema saving, piecewise linear through
    `none`, the baseline's three ratios and `no_desc` (every baseline at ratio 0)."""
    out = []
    for r in rows:
        if r["method"] not in VGC:
            continue
        cell = {"model": r["model"], "dataset": r["dataset"], "condition": r["condition"], "saved": r["schema_saved"],
                "accuracy": r[MAIN[r["dataset"]]]}
        for method in BASELINES:
            points = [(b["schema_saved"], b[MAIN[b["dataset"]]]) for b in rows
                      if (b["model"], b["dataset"]) == (r["model"], r["dataset"]) and b["method"] in {method, "none", "no_desc"}]
            y = stats.interpolate(points, r["schema_saved"])
            cell[f"{method}_at_same_saving"] = y
            cell[f"vgc_minus_{method}"] = None if y is None else cell["accuracy"] - y
        out.append(cell)
    return out


def frontier(rows):
    """Pareto membership over (schema saving, main metric) among every method's conditions, per model and dataset."""
    out = []
    for model, dataset in sorted({(r["model"], r["dataset"]) for r in rows}):
        group = sorted((r for r in rows if (r["model"], r["dataset"]) == (model, dataset) and r["method"] != "drop"),
                       key=lambda r: r["schema_saved"])
        flags = stats.pareto([(r["schema_saved"], r[MAIN[dataset]]) for r in group])
        out.append({"model": model, "dataset": dataset,
                    "pareto_frontier": ", ".join(f"{r['condition']} ({r['schema_saved']:.0%}, {r[MAIN[dataset]]:.3f})"
                                                 for r, on in zip(group, flags) if on)})
    return out


def monotonicity(rows):
    """RQ2's claim that accuracy falls as savings grow: per method, the steps (in order of saving, from `none`) where
    accuracy rose instead, and whether any condition is significantly above `none` (its paired interval excludes 0)."""
    out = []
    for model, dataset, method in sorted({(r["model"], r["dataset"], r["method"]) for r in rows
                                          if r["method"] in BASELINES + VGC}):
        group = sorted((r for r in rows if (r["model"], r["dataset"]) == (model, dataset)
                        and r["method"] in {method, "none"}), key=lambda r: (r["schema_saved"], r["method"] != "none"))
        acc = [r[MAIN[dataset]] for r in group]
        rises = [b - a for a, b in zip(acc, acc[1:]) if b > a]
        out.append({"model": model, "dataset": dataset, "method": method, "points": len(group),
                    "spearman_saving_vs_accuracy": stats.spearman([r["schema_saved"] for r in group], acc)
                    if len(group) > 2 else None,
                    "rises": len(rises), "largest_rise": max(rises, default=0.0),
                    "significant_gain_over_none": "yes" if any(r["delta_lo"] > 0 for r in group if r["method"] != "none") else "no",
                    "monotone": "yes" if not rises else "no"})
    return out


def by_turn(runs):
    """RoTBench split by conversation turn (first-turn tasks and `turn3/<scenario>`), each against no compression on
    the same turn, so the pooled numbers can be checked for a turn that behaves differently."""
    out = []
    for model, datasets in sorted(runs.items()):
        conds = datasets.get("rotbench", {})
        if "none" not in conds:
            continue
        for condition in sorted(conds, key=lambda c: ORDER.get(c, 99)):
            if len(conds[condition]) != len(conds["none"]):
                continue
            for turn, third in (("1", False), ("3", True)):
                pick = lambda rows: [r for r in rows if r["category"].startswith("turn3/") == third]
                rows, base = pick(conds[condition]), pick(conds["none"])
                if not rows:
                    continue
                r = summarize(model, "rotbench", condition, rows, base)
                out.append({"model": model, "condition": condition, "turn": turn, "n": r["n"],
                            "cf": r["cf"], "schema_saved": r["schema_saved"], "delta": r["delta_main"],
                            "delta_ci": f"[{r['delta_lo']:+.3f}, {r['delta_hi']:+.3f}]", "gained": r["gained"],
                            "lost": r["lost"], "mcnemar_p": r["mcnemar_p"]})
    return out


def bfcl_errors(runs):
    """BFCL failures by kind per (model, condition), re-scored from the stored replies with the current scorer."""
    tasks = {t.id: t for t in load_tasks("bfcl", ROOT / "data")}
    kinds = ("wrong_function", "call_count", "unexpected_param", "missing_param", "wrong_value", "unparsed")
    order = ORDER
    out = []
    for model, datasets in sorted(runs.items()):
        for condition, rows in sorted(datasets.get("bfcl", {}).items(), key=lambda kv: order.get(kv[0], 99)):
            errors = [score(tasks[r["id"]], r["reply"])["arg_error"] for r in rows]
            out.append({"model": model, "condition": condition, "failures": sum(e is not None for e in errors),
                        **{k: errors.count(k) for k in kinds}})
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=RUNS / "baselines")
    args = parser.parse_args(argv)
    runs = load(args.runs)
    order = ORDER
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
                   "repeat_aborted", "latency_p50_s", "latency_p95_s", "gen_tok_per_s", "delta_main", "delta_lo", "delta_hi", "gained",
                   "lost", "mcnemar_p"]
    parts = ["# Baseline results", "",
             "Main metric per dataset (change against no compression) and the share of schema tokens saved. "
             "MetaTool: selection accuracy; BFCL: argument (AST) accuracy; RoTBench: content filling (CF).", "",
             stats.to_markdown(headline(rows)), ""]
    parts += ["## Savings at no significant accuracy loss", "",
              "Largest schema-token saving per method whose main metric is not significantly below no compression "
              "(paired McNemar p ≥ 0.05, or a drop of at most 0.01), and the stricter version requiring both.", "",
              stats.to_markdown(iso_accuracy(rows)), ""]
    drops, drop_corr = ablations(rows, RUNS / "vgc")
    if drops:
        parts += ["## RQ1: per-kind ablations (accuracy)", "",
                  "`drop_<kind>` deletes every atom of one kind, with no τ gate. `delta_ci` is the paired 95% bootstrap "
                  "interval of the change against no compression; a kind is accuracy-redundant when it includes 0. "
                  "`judge_mean` and `judge_pass@0.8` are that model's fidelity scores for the kind.", "",
                  stats.to_markdown(drops), "", stats.to_markdown(drop_corr), ""]
    parts += ["## RQ2: accuracy at matched savings", "",
              "Each VGC point against every baseline interpolated at the same schema saving, through no compression, "
              "the baseline's ratios and no descriptions (ratio 0). Positive `vgc_minus_*` means VGC is more accurate at that saving.", "",
              stats.to_markdown(matched_savings(rows)), "",
              "### Pareto frontier (schema saving against main metric, all methods)", "",
              stats.to_markdown(frontier(rows)), "",
              "### Monotonicity", "",
              "Per method, from no compression in order of saving: the steps where accuracy rose, and whether any "
              "condition is significantly above no compression.", "", stats.to_markdown(monotonicity(rows)), ""]
    for model in sorted(runs):
        for dataset in DATASETS:
            subset = [r for r in rows if r["model"] == model and r["dataset"] == dataset]
            if not subset:
                continue
            metric_cols = [{m: f"{r[m]:.3f} [{r[m + '_lo']:.3f}, {r[m + '_hi']:.3f}]" for m in METRICS[dataset]} for r in subset]
            table = [{"condition": r["condition"], **mc, **{c: r[c] for c in detail_cols[1:]}} for r, mc in zip(subset, metric_cols)]
            parts += [f"## {model} · {dataset}", "", stats.to_markdown(table), ""]
    parts += ["## Main metric by category (no compression)", "", stats.to_markdown(categories(runs)), ""]
    turns = by_turn(runs)
    if any(t["turn"] == "3" for t in turns):
        parts += ["## RoTBench by turn", "",
                  "Content filling per turn: first-turn tasks and the third-turn tasks (`turn3/*`, which carry the "
                  "conversation history), each against no compression on the same turn.", "",
                  stats.to_markdown(turns), ""]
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
