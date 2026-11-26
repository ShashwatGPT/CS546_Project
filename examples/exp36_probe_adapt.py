"""Exp 36: VGC-Adapt with a label-free probe, and where it sits on the accuracy vs saving Pareto frontier.

No model calls: replays the per-task rows in runs/baselines/<model>/<dataset>/<condition>.jsonl.

Exp 35 set VGC-Adapt's optional-property knob on 50 LABELLED calibration tasks. Here the knob is set with no labels,
from the target model's own vanilla replies on n unlabelled queries (the probe; a deployment has these in its logs):

    u = share of the optional arguments the model filled whose value is not grounded: the value is not in the query
        (or the history), and is not one of the parameter's enum values, its default, or a boolean.

    u > U_REMOVE (0.5: most optional fills are invented)  ->  remove optional properties   (vgc_kind_b_rmopt)
    otherwise, or fewer than MIN_FILLS optional fills      ->  keep them, protect format spans (vgc_kind_b_fmt;
                                                              vgc_kind_b where a catalogue has no parameters)

The idea: an optional parameter the model fills with an invented value costs accuracy and tokens; one it fills from
the query, or from an enum or default, carries the call. U_REMOVE and MIN_FILLS were fixed on 2026-11-25 after seeing
u on BFCL and RoTBench (in-sample there); the held-out catalogue (Exp 26) and ToolQA are scored with them unchanged.

Outputs (runs/analysis/): exp36_probe.csv (u per model x dataset, how often each setting is chosen over SPLITS
probes, test accuracy and saving on the tasks outside the probe, next to Exp 35's labelled rule and the tuned
baselines), exp36_mechanism.csv (per task: did the vanilla reply hold an ungrounded optional fill, and what removing
optional properties did to that task), exp36_pareto.csv (every condition's mean accuracy change and saving over the
5 models, frontier membership) and exp36_probe_adapt.md.

    python3 examples/exp36_probe_adapt.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
import random
import statistics as st
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.exp35_adaptive import MAIN, MODELS, RUNS, family, load, pick, pick_adapt
from vgc import ToolSchema
from vgc.benchmarks import extract_json, load_tasks, rotbench_action

ROOT = Path(__file__).resolve().parent.parent
U_REMOVE, MIN_FILLS, PROBE, SPLITS = 0.5, 5, 50, 500
RETRIEVAL = ("bm25top", "dense")  # change which tools are shown: not schema compression


def parameters(tool):
    schema = ToolSchema(tool).to_dict()
    block = schema.get("parameters") or {}
    return block.get("properties") or {}, set(block.get("required") or [])


def calls(dataset, reply):
    try:
        if dataset == "bfcl":
            value = extract_json(reply)
            return [(c.get("name"), c.get("arguments")) for c in value if isinstance(c, dict)] if isinstance(value, list) else []
        return [rotbench_action(reply)]
    except (ValueError, TypeError, AttributeError):
        return []


def fills(dataset, task, reply):
    """(optional fills, ungrounded ones) in one vanilla reply."""
    text = (task.query + " " + " ".join(content for _, content in task.history)).lower()
    tools = {ToolSchema(t).to_dict().get("name"): t for t in task.tools}
    total = bad = 0
    for name, arguments in calls(dataset, reply):
        if name not in tools or not isinstance(arguments, dict):
            continue
        properties, required = parameters(tools[name])
        for key, value in arguments.items():
            if key not in properties or key in required:
                continue
            total += 1
            spec = properties[key] if isinstance(properties[key], dict) else {}
            if isinstance(value, bool) or value in (spec.get("enum") or []) or ("default" in spec and value == spec["default"]):
                continue
            text_value = str(value).strip().lower()
            bad += text_value in ("", "none", "null") or text_value not in text
    return total, bad


def frontier(points):
    """Names of the points no other point matches or beats on both accuracy change and saving."""
    return {a for a, (da, sa) in points.items()
            if not any(db >= da and sb >= sa and (db > da or sb > sa) for b, (db, sb) in points.items() if b != a)}


def main():
    rng = random.Random(0)
    probe_rows, mech_rows, pareto_rows, chosen = [], [], [], {}
    for dataset in MAIN:
        tasks = {t.id: t for t in load_tasks(dataset, ROOT / "data")}
        for model in MODELS:
            table, ids = load(model, dataset)
            default = "vgc_kind_b_fmt" if "vgc_kind_b_fmt" in table else "vgc_kind_b"
            remove = "vgc_kind_b_rmopt" if "vgc_kind_b_rmopt" in table else default
            per_task = {}
            for line in (RUNS / "baselines" / model / dataset / "none.jsonl").read_text(encoding="utf-8").splitlines():
                row = json.loads(line)
                per_task[row["id"]] = fills(dataset, tasks[row["id"]], row["reply"]) if dataset != "metatool" else (0, 0)

            def decide(sample):
                total, bad = sum(per_task[i][0] for i in sample), sum(per_task[i][1] for i in sample)
                return remove if total >= MIN_FILLS and bad / total > U_REMOVE else default

            total, bad = sum(v[0] for v in per_task.values()), sum(v[1] for v in per_task.values())
            chosen[(dataset, model)] = decide(ids)
            base = [c for c in table if family(c) == "base"]
            res = {k: [] for k in ("probe", "calibrated", "baselines_tuned")}
            picks = {}
            for _ in range(SPLITS):
                sample = rng.sample(ids, PROBE)
                held = set(sample)
                test = [i for i in ids if i not in held]
                none_acc = sum(table["none"][i][0] for i in test) / len(test)
                none_tok = sum(table["none"][i][1] for i in test)
                score = lambda c: (sum(table[c][i][0] for i in test) / len(test) - none_acc,
                                   1 - sum(table[c][i][1] for i in test) / none_tok)
                c = decide(sample)
                picks[c] = picks.get(c, 0) + 1
                res["probe"].append(score(c))
                res["calibrated"].append(score(pick_adapt(table, sample)))
                res["baselines_tuned"].append(score(pick(table, sample, base, "acc")))
            row = {"dataset": dataset, "model": model, "optional_fills": total,
                   "u_ungrounded": round(bad / total, 3) if total else "", "chosen_on_all_tasks": chosen[(dataset, model)],
                   "remove_chosen": round(picks.get(remove, 0) / SPLITS, 3) if remove != default else 0.0}
            for k, values in res.items():
                row[f"{k}_delta"] = round(st.mean(v[0] for v in values), 4)
                row[f"{k}_saved"] = round(st.mean(v[1] for v in values), 4)
            probe_rows.append(row)
            if remove != default:  # what removing optional properties does, by whether the vanilla reply invented one
                for flag in (True, False):
                    group = [i for i in ids if (per_task[i][1] > 0) == flag]
                    if group:
                        gained = sum(table[remove][i][0] and not table[default][i][0] for i in group)
                        lost = sum(table[default][i][0] and not table[remove][i][0] for i in group)
                        mech_rows.append({"dataset": dataset, "model": model, "vanilla_invented_optional": flag,
                                          "tasks": len(group), "gained_by_removing": gained, "lost_by_removing": lost,
                                          "net_per_task": round((gained - lost) / len(group), 4)})
    summary = {}
    with (RUNS / "baselines" / "summary.csv").open() as stream:
        for r in csv.DictReader(stream):
            if r["method"] not in RETRIEVAL:
                summary.setdefault(r["dataset"], {}).setdefault(r["condition"], {})[r["model"].replace(":", "_")] = (
                    float(r["delta_main"]), float(r["schema_saved"]))
    notes = {}
    for dataset in MAIN:
        by = {c: m for c, m in summary[dataset].items() if len(m) == len(MODELS)}
        points = {c: (st.mean(v[0] for v in m.values()), st.mean(v[1] for v in m.values())) for c, m in by.items()}
        picks = [chosen[(dataset, m)] for m in MODELS]
        points["VGC-Adapt"] = (st.mean(by[c][m][0] for c, m in zip(picks, MODELS)),
                               st.mean(by[c][m][1] for c, m in zip(picks, MODELS)))
        front = frontier(points)
        per_model = 0
        for c, m in zip(picks, MODELS):
            own = {k: v[m] for k, v in summary[dataset].items() if m in v}
            per_model += c in frontier(own)
        notes[dataset] = (points["VGC-Adapt"], "VGC-Adapt" in front, per_model, sorted(front, key=lambda c: points[c][1]), points)
        for c, (delta, saved) in sorted(points.items(), key=lambda kv: kv[1][1]):
            fam = "adapt" if c == "VGC-Adapt" else "ours" if c.startswith(("vgc", "xfer_vgc", "hist_vgc")) else "none" if c == "none" else "other"
            pareto_rows.append({"dataset": dataset, "condition": c, "family": fam, "delta": round(delta, 4),
                                "saved": round(saved, 4), "on_frontier": int(c in front)})
    out = RUNS / "analysis"
    for name, rows in (("exp36_probe", probe_rows), ("exp36_mechanism", mech_rows), ("exp36_pareto", pareto_rows)):
        with (out / f"{name}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    mean = lambda dataset, key: st.mean(r[key] for r in probe_rows if r["dataset"] == dataset)
    lines = ["# Exp 36: VGC-Adapt with a label-free probe; Pareto position", "",
             f"Probe: {PROBE} unlabelled tasks, {SPLITS} random probes; remove optional properties when u > {U_REMOVE} "
             f"(at least {MIN_FILLS} optional fills). Accuracy is the change from vanilla on the tasks outside the probe.", "",
             "## u (share of the model's optional fills that are not grounded), all tasks", "",
             "| dataset | " + " | ".join(m.split("-")[0] for m in MODELS) + " |", "|---|" + "---|" * len(MODELS)]
    for dataset in MAIN:
        cells = [r["u_ungrounded"] for r in probe_rows if r["dataset"] == dataset]
        lines.append(f"| {dataset} | " + " | ".join(f"{c:.2f}" if c != "" else "no optional fills" for c in cells) + " |")
    lines += ["", "## Probe rule vs labelled rule vs tuned baselines (mean over the 5 models)", "",
              "| dataset | remove chosen | probe (no labels): delta | saved | Exp 35 (50 labels): delta | saved | baselines tuned on 50 labels: delta | saved |",
              "|---|---|---|---|---|---|---|---|"]
    for dataset in MAIN:
        lines.append(f"| {dataset} | {mean(dataset, 'remove_chosen'):.0%} | {mean(dataset, 'probe_delta'):+.3f} | {mean(dataset, 'probe_saved'):.1%} | "
                     f"{mean(dataset, 'calibrated_delta'):+.3f} | {mean(dataset, 'calibrated_saved'):.1%} | "
                     f"{mean(dataset, 'baselines_tuned_delta'):+.3f} | {mean(dataset, 'baselines_tuned_saved'):.1%} |")
    lines += ["", "## Mechanism: effect of removing optional properties, by whether the vanilla reply invented an optional value", "",
              "| dataset | vanilla invented one | tasks (5 models) | gained | lost | net per task |", "|---|---|---|---|---|---|"]
    for dataset in MAIN:
        for flag in (True, False):
            group = [r for r in mech_rows if r["dataset"] == dataset and r["vanilla_invented_optional"] == flag]
            if group:
                n, g, l = (sum(r[k] for r in group) for k in ("tasks", "gained_by_removing", "lost_by_removing"))
                lines.append(f"| {dataset} | {'yes' if flag else 'no'} | {n} | {g} | {l} | {(g - l) / n:+.3f} |")
    lines += ["", "## Pareto frontier (mean over the 5 models, every non-retrieval condition run on all 5)", ""]
    for dataset in MAIN:
        (delta, saved), on, per_model, front, points = notes[dataset]
        lines.append(f"- **{dataset}**: VGC-Adapt {delta:+.3f} at {saved:.1%} saved; on the mean frontier: {'yes' if on else 'NO'}; "
                     f"on the model's own frontier in {per_model} of {len(MODELS)} models. Frontier: "
                     + ", ".join(f"{c} ({points[c][0]:+.3f}, {points[c][1]:.1%})" for c in front) + ".")
    (out / "exp36_probe_adapt.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
