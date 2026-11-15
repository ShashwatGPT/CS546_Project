"""Exp 5 (AnalysisVGC 10.3): per-atom harm estimated from E18's random-deletion seeds, against the rebuild score.

VGC deletes an atom when the model can rebuild it (score ≥ τ); the claim under test is that a high rebuild score means
deleting the atom does little harm. E18's random@τ_s0..s2 tables delete random atoms (seeded order, then matched to
vgc@τ's saving), so for one atom some seeds delete it and others keep it, at the same τ and on the same tasks: a
randomised assignment. The deleted set of every table entry is recovered exactly: the table schema is matched against
the deletion sets build_tier1.py's seeded order produces (ordered_deletion, k = 0..n); an atom counts as deleted when it
or an atom containing it is in the set.

Estimator (per model and dataset). Outcome per task and condition: y = 1[none right] - 1[condition right] (harm > 0).
An atom's tasks are those whose gold tool is the atom's tool. For each τ in which the seeds disagree on the atom,
harm_τ = mean y over (tasks × seeds deleting it) - mean y over (tasks × seeds keeping it); harm = the mean over such τ.
Other atoms deleted at the same time are random noise, not bias, since the seeds' orders are independent of the atom.
Reported: atoms with an estimate (identified), Spearman ρ(rebuild score, harm) with a 95% bootstrap interval over tools
(atoms of one tool share tasks), a bootstrap two-sided p, and mean harm by score band. Holm over the ρ rows.
Expected if the proxy is right: ρ < 0 (high score, low harm).

    python3 examples/exp5_atom_harm.py   ->  runs/analysis/exp5_atom_harm.csv, exp5_atom_harm.md
"""
from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_tier1 import ordered_deletion
from examples.e18_paired import MAIN, RUNS, holm, load_rows, write
from examples.score_vgc import atom_from, read_lines
from vgc import ToolSchema, ToolSchemaAtomizer, stats
from vgc.benchmarks import load_tasks, rotbench_action
from vgc.core import is_within

ROOT = Path(__file__).resolve().parent.parent
DATASETS = ("bfcl", "metatool", "rotbench", "rotbench_noisy")
TAUS, SEEDS = ("0.95", "0.8", "0.5"), (0, 1, 2)
BANDS = ((0.0, 0.5), (0.5, 0.8), (0.8, 1.01))
FIELDS = ["model", "dataset", "metric", "atoms_scored", "atoms_identified", "tools", "unmatched_entries", "spearman",
          "ci_lo", "ci_hi", "p_boot", "p_holm", "harm_below_0.5", "n_below_0.5", "harm_0.5_0.8", "n_0.5_0.8",
          "harm_at_least_0.8", "n_at_least_0.8"]
BOOT = 2000


def gold_names(task):
    if task.dataset == "metatool":
        return {task.gold}
    if task.dataset == "bfcl":
        return {name for call in task.gold for name in call}
    return {a for a, _ in map(rotbench_action, task.gold) if a}


def main():
    atomizer = ToolSchemaAtomizer()
    out = []
    models = sorted(p.name for p in (RUNS / "vgc").iterdir() if (p / "compressed_tools_extra.json").exists())
    tasks_by = {d: load_tasks(d, ROOT / "data") for d in DATASETS}
    for model in models:
        extra = json.loads((RUNS / "vgc" / model / "compressed_tools_extra.json").read_text(encoding="utf-8"))
        conds = [f"random@{t}_s{s}" for t in TAUS for s in SEEDS]
        if any(c not in extra for c in conds):
            continue
        scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                  for r in read_lines(RUNS / "vgc" / model / "scores.jsonl")}
        for dataset in DATASETS:
            metric = MAIN[dataset]
            rows = {c: load_rows(RUNS, model, dataset, c) for c in ["none"] + conds}
            if any(v is None for v in rows.values()):
                continue
            tool_tasks, tool_of = defaultdict(list), {}
            for t in tasks_by[dataset]:
                if t.id not in rows["none"] or any(t.id not in rows[c] for c in conds):
                    continue
                names = gold_names(t)
                for tool in t.tools:
                    if tool.get("name") in names:
                        fp = ToolSchema(tool).fingerprint()
                        tool_tasks[fp].append(t.id)
                        tool_of[fp] = tool
            harm, score_of, cluster, unmatched = {}, {}, {}, 0
            for fp, ids in tool_tasks.items():
                if fp not in scores:
                    continue
                s = scores[fp]
                atoms = list(s)
                schema = ToolSchema(tool_of[fp])
                deleted = {}  # (tau, seed) -> set of deleted atoms
                for seed in SEEDS:
                    order = sorted(s, key=lambda a: (repr(a.path), a.kind))
                    random.Random(f"{seed}:{fp}").shuffle(order)
                    seq = []
                    for k in range(len(order) + 1):
                        dset = ordered_deletion(atoms, order, k)
                        seq.append((atomizer.delete(schema, dset).to_dict(), dset))
                    for tau in TAUS:
                        target = extra[f"random@{tau}_s{seed}"].get(fp)
                        match = next((dset for sch, dset in seq if sch == target), None)
                        if match is None:
                            unmatched += 1
                            continue
                        deleted[(tau, seed)] = {a for a in atoms if any(a == d or is_within(a.path, d.path)
                                                                        for d in match)}
                y = {c: sum(float(bool(rows["none"][i][metric])) - float(bool(rows[c][i][metric])) for i in ids)
                     / len(ids) for c in conds}
                for a in atoms:
                    parts = []
                    for tau in TAUS:
                        dl = [seed for seed in SEEDS if (tau, seed) in deleted and a in deleted[(tau, seed)]]
                        kp = [seed for seed in SEEDS if (tau, seed) in deleted and a not in deleted[(tau, seed)]]
                        if dl and kp:
                            parts.append(sum(y[f"random@{tau}_s{x}"] for x in dl) / len(dl)
                                         - sum(y[f"random@{tau}_s{x}"] for x in kp) / len(kp))
                    if parts:
                        key = (fp, a)
                        harm[key], score_of[key], cluster[key] = sum(parts) / len(parts), s[a], fp
            keys = list(harm)
            row = {"model": model, "dataset": dataset, "metric": metric,
                   "atoms_scored": sum(len(scores[fp]) for fp in tool_tasks if fp in scores),
                   "atoms_identified": len(keys), "tools": len(set(cluster.values())), "unmatched_entries": unmatched}
            if len(keys) >= 10:
                xs, ys = [score_of[k] for k in keys], [harm[k] for k in keys]
                rho = stats.spearman(xs, ys)
                by_tool = defaultdict(list)
                for k in keys:
                    by_tool[cluster[k]].append(k)
                tools = list(by_tool)
                rng, boots = random.Random(0), []
                for _ in range(BOOT):
                    pick = [k for _ in tools for k in by_tool[tools[rng.randrange(len(tools))]]]
                    r = stats.spearman([score_of[k] for k in pick], [harm[k] for k in pick])
                    if r == r:
                        boots.append(r)
                boots.sort()
                lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
                p = min(1.0, 2 * min(sum(b <= 0 for b in boots), sum(b >= 0 for b in boots)) / len(boots))
                row.update({"spearman": rho, "ci_lo": lo, "ci_hi": hi, "p_boot": max(p, 1 / len(boots))})
                for (a, b), name in zip(BANDS, ("below_0.5", "0.5_0.8", "at_least_0.8")):
                    band = [harm[k] for k in keys if a <= score_of[k] < b]
                    row[f"harm_{name}"] = sum(band) / len(band) if band else float("nan")
                    row[f"n_{name}"] = len(band)
            out.append(row)
            print(model, dataset, {k: row.get(k) for k in ("atoms_identified", "spearman", "ci_lo", "ci_hi",
                                                             "unmatched_entries")}, flush=True)
    tested = [r for r in out if "p_boot" in r]
    for r, q in zip(tested, holm([r["p_boot"] for r in tested])):
        r["p_holm"] = q
    path = RUNS / "analysis/exp5_atom_harm.csv"
    write(out, FIELDS, path)
    f = lambda r, k: "—" if k not in r or r[k] != r[k] else f"{r[k]:+.3f}"
    lines = ["# Exp 5: per-atom harm from E18's random seeds vs the rebuild score", "",
             "harm = mean flip (none right → condition wrong, minus the reverse) when the atom is deleted minus when it is "
             "kept, across seeds at the same τ, on tasks whose gold tool holds the atom. ρ = Spearman(score, harm); "
             "the proxy predicts ρ < 0. 95% CI and p by bootstrap over tools; Holm over rows.", "",
             "| model | dataset | atoms identified / scored | ρ | 95% CI | Holm p | harm, score < .5 | .5–.8 | ≥ .8 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        ci = f"[{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}]" if "ci_lo" in r else "—"
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['atoms_identified']} / {r['atoms_scored']} | "
                     f"{f(r, 'spearman')} | {ci} | {r['p_holm']:.3g} | " if "p_holm" in r else
                     f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['atoms_identified']} / {r['atoms_scored']} | — | — | — | ")
        lines[-1] += f"{f(r, 'harm_below_0.5')} | {f(r, 'harm_0.5_0.8')} | {f(r, 'harm_at_least_0.8')} |"
    path.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
