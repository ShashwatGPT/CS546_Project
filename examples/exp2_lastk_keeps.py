"""Exp 2 (AnalysisVGC 10.3, test B): what last-k keeps that first-k drops.

first@r keeps the first share r of each description's tokens and drops the end; last@r keeps the end. Hypothesis H2:
description endings carry the value formats and examples content filling needs. For each task, `cue` = 1 if the span
first@r dropped from any description of the task's gold tool(s) (tool and parameter descriptions) contains a format or
example cue (CUE below: e.g./i.e./for example/such as, format words, date patterns, units, digits, quoted values).
The span is the original minus first@r's kept prefix (data/baselines/compressed_text.json, the committed tables).

Per model, dataset (RoTBench clean and noisy: cf; BFCL: arguments) and r, tasks are split into
    last_only   last@r right and first@r wrong
    first_only  first@r right and last@r wrong
    all         every task with a gold tool description
and the cue rate is compared between last_only and first_only (Fisher's exact test, two-sided), with the all-task rate as
the base rate. Holm over the per-model rows as one family; a pooled row per dataset and r sums the counts over models
(task-model pairs, not independent across models: descriptive only, no test).

    python3 examples/exp2_lastk_keeps.py   ->  runs/analysis/exp2_lastk_keeps.csv, exp2_lastk_keeps.md
"""
from __future__ import annotations

import json
from math import comb
from pathlib import Path
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import RUNS, holm, load_rows, write
from vgc.benchmarks import load_tasks, rotbench_action

ROOT = Path(__file__).resolve().parent.parent
DATASETS = {"rotbench": "cf", "rotbench_noisy": "cf", "bfcl": "arguments"}
RATIOS = ("0.75", "0.5", "0.25")
CUE = re.compile(r"e\.g\.|i\.e\.|\bfor example\b|\bexample\b|\bsuch as\b|\bformat\b|\bformatted\b|YYYY|\bMM\b|\bDD\b|"
                 r"\bISO\b|\bunit(s)?\b|\bseconds?\b|\bminutes?\b|\bhours?\b|\bdays?\b|\bkm\b|\bmiles?\b|\bcelsius\b|"
                 r"\bfahrenheit\b|%|\d|'[^']{1,40}'|\"[^\"]{1,40}\"|`[^`]{1,40}`|\bdefault(s)?\b", re.I)
FIELDS = ["model", "dataset", "metric", "r", "n_all", "cue_all", "n_last_only", "cue_last_only", "n_first_only",
          "cue_first_only", "diff_last_minus_first", "p_fisher", "p_holm"]


def descriptions(tool):
    out = [tool.get("description") or ""]
    params = tool.get("parameters") or {}
    stack = list((params.get("properties") or {}).values()) if isinstance(params, dict) else []
    while stack:
        prop = stack.pop()
        if not isinstance(prop, dict):
            continue
        if isinstance(prop.get("description"), str):
            out.append(prop["description"])
        for key in ("properties",):
            if isinstance(prop.get(key), dict):
                stack.extend(prop[key].values())
        if isinstance(prop.get("items"), dict):
            stack.append(prop["items"])
    return [d for d in out if d]


def gold_names(task):
    if task.dataset == "bfcl":
        return {name for call in task.gold for name in call}
    return {a for a, _ in map(rotbench_action, task.gold) if a}


def dropped(original, kept):
    kept = kept.strip()
    if original.startswith(kept):
        return original[len(kept):]
    i = original.find(kept[-20:]) if kept else -1
    return original[i + len(kept[-20:]):] if i >= 0 else original[len(kept):]


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, b], [c, d]] (rows: groups; columns: cue, no cue)."""
    n, r1, c1 = a + b + c + d, a + b, a + c
    if n == 0 or r1 in (0, n) or c1 in (0, n):
        return 1.0
    total = comb(n, c1)
    prob = lambda x: comb(r1, x) * comb(n - r1, c1 - x) / total
    observed = prob(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    return min(1.0, sum(p for x in range(lo, hi + 1) if (p := prob(x)) <= observed * (1 + 1e-9)))


def main():
    table = json.loads((ROOT / "data/baselines/compressed_text.json").read_text(encoding="utf-8"))
    models = sorted(p.name for p in (RUNS / "baselines").iterdir() if p.is_dir())
    out, missing_text = [], 0
    for dataset, metric in DATASETS.items():
        tasks = {t.id: t for t in load_tasks(dataset, ROOT / "data")}
        for r in RATIOS:
            first = table.get(f"first@{r}", {})
            cue = {}
            for i, t in tasks.items():
                names = gold_names(t)
                descs = [d for tool in t.tools if tool.get("name") in names for d in descriptions(tool)]
                spans = []
                for d in descs:
                    if d not in first:
                        missing_text += 1
                        continue
                    spans.append(dropped(d, first[d]))
                if spans:
                    cue[i] = int(any(CUE.search(s) for s in spans))
            pooled = {"n_all": 0, "cue_all": 0, "lo": [0, 0], "fo": [0, 0]}
            for model in models:
                a, b = load_rows(RUNS, model, dataset, f"last@{r}"), load_rows(RUNS, model, dataset, f"first@{r}")
                if a is None or b is None:
                    continue
                ids = [i for i in sorted(set(a) & set(b)) if i in cue]
                lo = [i for i in ids if a[i][metric] and not b[i][metric]]
                fo = [i for i in ids if b[i][metric] and not a[i][metric]]
                k_lo, k_fo, k_all = sum(cue[i] for i in lo), sum(cue[i] for i in fo), sum(cue[i] for i in ids)
                row = {"model": model, "dataset": dataset, "metric": metric, "r": float(r), "n_all": len(ids),
                       "cue_all": k_all / len(ids) if ids else float("nan"), "n_last_only": len(lo),
                       "cue_last_only": k_lo / len(lo) if lo else float("nan"), "n_first_only": len(fo),
                       "cue_first_only": k_fo / len(fo) if fo else float("nan"),
                       "p_fisher": fisher(k_lo, len(lo) - k_lo, k_fo, len(fo) - k_fo)}
                if lo and fo:
                    row["diff_last_minus_first"] = row["cue_last_only"] - row["cue_first_only"]
                out.append(row)
                pooled["n_all"] += len(ids); pooled["cue_all"] += k_all
                pooled["lo"][0] += k_lo; pooled["lo"][1] += len(lo)
                pooled["fo"][0] += k_fo; pooled["fo"][1] += len(fo)
            if pooled["n_all"]:
                lo_rate = pooled["lo"][0] / pooled["lo"][1] if pooled["lo"][1] else float("nan")
                fo_rate = pooled["fo"][0] / pooled["fo"][1] if pooled["fo"][1] else float("nan")
                out.append({"model": "pooled", "dataset": dataset, "metric": metric, "r": float(r),
                            "n_all": pooled["n_all"], "cue_all": pooled["cue_all"] / pooled["n_all"],
                            "n_last_only": pooled["lo"][1], "cue_last_only": lo_rate,
                            "n_first_only": pooled["fo"][1], "cue_first_only": fo_rate,
                            "diff_last_minus_first": lo_rate - fo_rate})
    tested = [r for r in out if r["model"] != "pooled" and "p_fisher" in r]
    for r, q in zip(tested, holm([r["p_fisher"] for r in tested])):
        r["p_holm"] = q
    path = RUNS / "analysis/exp2_lastk_keeps.csv"
    write(out, FIELDS, path)
    f = lambda x: "—" if x != x else f"{x:.3f}"
    lines = ["# Exp 2: what last-k keeps that first-k drops (test B)", "",
             "Cue = a format/example cue in the span first@r dropped from the gold tool's descriptions. last_only = "
             "tasks last@r gets right and first@r wrong; first_only = the reverse. Fisher exact last_only vs "
             f"first_only, Holm over per-model rows. Descriptions missing from the table: {missing_text} (skipped).", "",
             "| model | dataset | r | cue (all) | n last-only | cue (last-only) | n first-only | cue (first-only) | Holm p |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['r']:g} | {f(r['cue_all'])} | {r['n_last_only']} | "
                     f"{f(r['cue_last_only'])} | {r['n_first_only']} | {f(r['cue_first_only'])} | "
                     f"{f(r['p_holm']) if 'p_holm' in r else '—'} |")
    path.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
