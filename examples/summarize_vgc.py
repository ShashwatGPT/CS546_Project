"""Summarize VGC's own metrics: scoring cost, RQ1 redundancy by component, and RQ3 peakedness against compressibility.

RQ3 is answered at a fixed accuracy: savings@A of a tool is the largest share of its schema that VGC (any `vgc@τ` or
`vgc_text@τ`) deletes while the accuracy of the benchmark tasks whose gold call uses that tool stays at least A times
its accuracy under no compression (runs/baselines/<model>/<dataset>/*.jsonl). The grid-based compressibility (judge
scores only, no accuracy) is kept as a secondary result.

Reads runs/vgc/<model>/scores.jsonl and regenerations.jsonl (examples/score_vgc.py) and runs/peakedness/<model>.jsonl
(examples/run_peakedness.py); writes runs/vgc/summary.md and runs/vgc/rq3_tools.csv. Downstream accuracy for VGC is in
runs/baselines/summary.md next to the baselines. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
from statistics import fmean
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, stats
from vgc.baselines import VGC_METHODS, apply_table, parse_condition
from vgc.benchmarks import DATASETS, load_tasks

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")  # results root; another setting writes its own (e.g. runs_campuscluster)
PEAK = ("peakedness", "name_agreement", "exact_name")
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}


def gold_tools(task) -> set:
    """Names of the tools the task's gold answer calls."""
    if task.dataset == "metatool":
        return {task.gold}
    if task.dataset == "bfcl":
        return {name for call in task.gold for name in call}
    return {m for answer in task.gold for m in re.findall(r"Action:\s*(\S+)", answer)}


def savings_at_accuracy(model: str, runs: Path, peaks: dict, levels=HYPERPARAMETERS.rq3_accuracy_levels):
    """Per (dataset, tool): accuracy of its tasks under `none` and each VGC condition, the tool's own share of schema
    characters deleted under that condition, and savings@A for each A. Tools whose tasks all fail under `none` are
    left out (any saving would qualify) and counted."""
    folder = runs / "baselines" / model
    table = json.loads((runs / "vgc" / model / "compressed_tools.json").read_text(encoding="utf-8"))
    out, skipped = [], {}
    for dataset in DATASETS:
        files = {f.stem: f for f in (folder / dataset).glob("*.jsonl")}
        if "none" not in files:
            continue
        conds = [c for c in files if c != "none" and parse_condition(c)[0] in VGC_METHODS and c in table]
        correct = {c: {json.loads(l)["id"]: float(json.loads(l)[MAIN[dataset]]) for l in files[c].open()}
                   for c in ["none"] + conds}
        per_tool = {}
        for task in load_tasks(dataset, ROOT / "data"):
            by_name = {t["name"]: t for t in task.tools}
            for name in gold_tools(task) & set(by_name):
                key = ToolSchema(by_name[name]).fingerprint()
                per_tool.setdefault(key, (by_name[name], []))[1].append(task.id)
        skipped[dataset] = 0
        for key, (tool, ids) in per_tool.items():
            if key not in peaks or not all(i in correct[c] for c in correct for i in ids):
                continue
            base = fmean(correct["none"][i] for i in ids)
            if base == 0:
                skipped[dataset] += 1
                continue
            size = len(json.dumps(tool, ensure_ascii=False))
            points = [(0.0, base)] + [(1 - len(json.dumps(apply_table(tool, c, table), ensure_ascii=False)) / size,
                                       fmean(correct[c][i] for i in ids)) for c in conds]
            row = {"model": model, "dataset": dataset, "tool": tool["name"], "tasks": len(ids), "accuracy_none": base}
            for a in levels:
                row[f"savings@{a:g}"] = max(saved for saved, acc in points if acc >= a * base - 1e-9)
            row.update({p: peaks[key][p] for p in ("peakedness", "name_agreement")})
            out.append(row)
    return out, skipped


def accuracy_correlations(rows, skipped, levels=HYPERPARAMETERS.rq3_accuracy_levels):
    """Spearman ρ (95% bootstrap interval) of savings@A against peakedness and name agreement, per model and dataset."""
    out = []
    for model, dataset in sorted({(r["model"], r["dataset"]) for r in rows}):
        # Sorted so the seeded bootstrap does not depend on set iteration order (PYTHONHASHSEED).
        subset = sorted((r for r in rows if (r["model"], r["dataset"]) == (model, dataset)),
                        key=lambda r: (r["tool"], r["tasks"], r["accuracy_none"]))
        if len(subset) < 5:
            continue
        for a in levels:
            ys = [r[f"savings@{a:g}"] for r in subset]
            row = {"model": model, "dataset": dataset, "A": a, "tools": len(subset),
                   "tools_failing_under_none": skipped.get((model, dataset), 0),
                   "tasks": sum(r["tasks"] for r in subset), f"mean_savings": fmean(ys)}
            for p in ("peakedness", "name_agreement"):
                xs = [r[p] for r in subset]
                lo, hi = stats.spearman_ci(xs, ys)
                row[f"rho_{p}"] = stats.spearman(xs, ys)
                row[f"rho_{p}_ci"] = f"[{lo:+.2f}, {hi:+.2f}]"
            out.append(row)
    return out


def cost(model, regenerations, scores):
    atoms = sum(len(r["atoms"]) for r in regenerations)
    g = lambda rows, k: sum(r["usage"][k] for r in rows)
    return {"model": model, "tools": len(scores), "atoms": atoms,
            "regeneration_requests": g(regenerations, "requests"), "judge_requests": g(scores, "requests"),
            "regeneration_failure_rate": sum(r["regeneration_failures"] for r in regenerations) / max(atoms, 1),
            "judge_failure_rate": sum(r["judge_failures"] for r in scores) / max(atoms, 1),
            "prompt_tokens": g(regenerations, "prompt_tokens") + g(scores, "prompt_tokens"),
            "completion_tokens": g(regenerations, "completion_tokens") + g(scores, "completion_tokens"),
            "tool_seconds_regenerate": sum(r["seconds"] for r in regenerations),
            "tool_seconds_judge": sum(r["seconds"] for r in scores)}


NOISY = "rotbench_noisy"  # perturbed tool names by design: reported on its own, never pooled into `all` (user, 2026-11-12)


def is_clean(row) -> bool:
    """A tool that appears in any clean dataset (a noisy tool the noise left unchanged counts in both groups)."""
    return any(d != NOISY for d in row["datasets"])


def correlations(model, rows):
    """Spearman ρ per dataset; `all` pools the clean datasets only, rotbench_noisy has its own row."""
    out = []
    for dataset in ("all",) + DATASETS:
        subset = [r for r in rows if (is_clean(r) if dataset == "all" else dataset in r["datasets"])]
        if len(subset) < 3:
            continue
        row = {"model": model, "dataset": dataset, "tools": len(subset)}
        for p in PEAK:
            row[f"mean_{p}"] = fmean(r[p] for r in subset)
        for p in ("peakedness", "name_agreement"):
            row[f"spearman_{p}_vs_compressibility"] = stats.spearman([r[p] for r in subset],
                                                                     [r["compressibility"] for r in subset])
            row[f"spearman_{p}_vs_mean_score"] = stats.spearman([r[p] for r in subset], [r["mean_score"] for r in subset])
        out.append(row)
    return out


def terciles(model, rows, key="peakedness", tools="clean"):
    """Tools split into thirds by peakedness: mean compressibility and saving at each evaluated τ."""
    ordered = sorted(rows, key=lambda r: r[key])
    n = len(ordered)
    out = []
    for i, label in enumerate(("low", "middle", "high")):
        part = ordered[i * n // 3:(i + 1) * n // 3]
        if part:
            out.append({"model": model, "tool_set": tools, "tercile": label, "tools": len(part),
                        f"{key}_range": f"{part[0][key]:.2f}–{part[-1][key]:.2f}",
                        "mean_score": fmean(r["mean_score"] for r in part),
                        "compressibility": fmean(r["compressibility"] for r in part),
                        **{f"saved@{t}": fmean(r[f"saved@{t}"] for r in part) for t in HYPERPARAMETERS.vgc_eval_taus}})
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    atomizer = ToolSchemaAtomizer()
    tools = unique_tools()
    grid = sorted(set(HYPERPARAMETERS.tau_sweep) | set(HYPERPARAMETERS.vgc_eval_taus), reverse=True)
    costs, kinds, corr, thirds, per_tool = [], [], [], [], []
    fixed_rows, fixed_skipped = [], {}
    for folder in sorted(p for p in (args.runs / "vgc").iterdir() if p.is_dir()):
        model = folder.name
        scores = read_lines(folder / "scores.jsonl")
        if not scores:
            continue
        costs.append(cost(model, read_lines(folder / "regenerations.jsonl"), scores))
        entries = {d: [] for d in DATASETS}
        tables = {}
        for row in scores:
            tool, datasets = tools[row["fingerprint"]]
            table = {atom_from(s["atom"]): s["score"] for s in row["scores"]}
            tables[row["fingerprint"]] = (ToolSchema(tool), table, datasets)
            for d in datasets:
                entries[d].append((ToolSchema(tool), table))
        for d, items in entries.items():
            kinds += [{"model": model, "dataset": d, **r} for r in stats.kind_table(items, atomizer)]
        peaks = {r["fingerprint"]: r for r in read_lines(args.runs / "peakedness" / f"{model}.jsonl")}
        rows = []
        for key, (schema, table, datasets) in tables.items():
            if key not in peaks or not table:
                continue
            t = stats.tool_table([(schema, table)], atomizer, grid)[0]
            rows.append({"model": model, "tool": schema.name, "datasets": datasets, "atoms": t["atoms"],
                         "mean_score": t["mean_score"], "compressibility": t["compressibility"],
                         **{f"saved@{tau}": t[f"saved@{tau}"] for tau in HYPERPARAMETERS.vgc_eval_taus},
                         **{p: peaks[key][p] for p in PEAK}, "distinct_names": peaks[key]["distinct_names"]})
        if peaks and (folder / "compressed_tools.json").exists():
            found, skipped = savings_at_accuracy(model, args.runs, peaks)
            fixed_rows += found
            fixed_skipped.update({(model, d): n for d, n in skipped.items()})
        if rows:
            corr += correlations(model, rows)
            thirds += terciles(model, [r for r in rows if is_clean(r)])
            thirds += terciles(model, [r for r in rows if NOISY in r["datasets"]], tools=NOISY)
            per_tool += rows
    out = args.runs / "vgc"
    if per_tool:
        stats.to_csv([{**r, "datasets": "+".join(r["datasets"])} for r in per_tool], str(out / "rq3_tools.csv"))
    if fixed_rows:
        stats.to_csv(fixed_rows, str(out / "rq3_savings_at_accuracy.csv"))
    parts = ["# VGC results", "",
             "Downstream accuracy for `vgc@τ` is in `runs/baselines/summary.md`, beside the baselines.", "",
             "## Scoring cost and failures", "", stats.to_markdown(costs), "",
             "## RQ1: redundancy by component (per-atom fidelity scores)", "",
             "`pass@τ` is the share of atoms of that kind whose reconstruction scored at least τ.", "",
             stats.to_markdown(kinds), "",
             "## RQ3: name peakedness against savings at a fixed accuracy", "",
             "savings@A: per tool, the largest share of its schema characters deleted by any `vgc@τ` or `vgc_text@τ` "
             "while the accuracy of the tasks whose gold call uses it stays at least A × its accuracy under no "
             "compression (0 when no condition qualifies). Tools whose tasks all fail under no compression are left out "
             "and counted. ρ is Spearman's, with a 95% bootstrap interval over tools. Per-tool rows: "
             "`runs/vgc/rq3_savings_at_accuracy.csv`.", "", stats.to_markdown(accuracy_correlations(fixed_rows, fixed_skipped)), "",
             "## RQ3 (secondary): name peakedness against grid compressibility", "",
             "Peakedness (N=32, t=0.4, α=0.2): share of sampled names within normalized edit distance α of the greedy "
             "name. Name agreement: share within α of the actual name. Compressibility: mean share of the schema "
             "deleted over the τ grid. Spearman ρ per dataset. `all` pools the clean datasets only; rotbench_noisy, whose "
             "tool names are perturbed by design, is reported on its own row and never pooled.", "", stats.to_markdown(corr), "",
             "### By peakedness tercile", "", "Clean tools and rotbench_noisy tools (`tool_set`) are split separately.", "",
             stats.to_markdown(thirds), ""]
    (out / "summary.md").write_text("\n".join(parts), encoding="utf-8")
    print(f"Wrote {out / 'summary.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
