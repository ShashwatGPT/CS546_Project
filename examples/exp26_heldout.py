"""Exp 26 analysis: the held-out catalogue (BFCL v3 live_simple + live_multiple, 600 tasks, 775 tools; data_heldout,
runs_heldout). Nothing was tuned on it.

No model calls. Per model (Qwen 7B, Llama 8B) and condition: argument accuracy, schema-token saving, and the paired
change against `none` (exact two-sided sign test on discordant tasks, Holm over the conditions of a model).

VGC-Adapt, with everything frozen before these runs (ad73156):
  probe (Exp 36): u = share of the optional arguments the model filled in its vanilla replies whose value is not
      grounded; u > 0.5 with at least 5 fills -> vgc_kind_b_rmopt, else vgc_kind_b_fmt. Decided once on all tasks
      and on 500 probes of 50 unlabelled tasks (accuracy and saving on the tasks outside the probe).
  labelled rule (Exp 35): the knob set on 50 labelled tasks, same 500 splits.
  baselines tuned on the same 50 labelled tasks (most accurate of first / last / LLMLingua-2 / no_desc / none).

    python3 examples/exp26_heldout.py   ->  runs/analysis/exp26_heldout.csv, exp26_adapt.csv, exp26_heldout.md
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

from examples.exp35_adaptive import family, pick, pick_adapt
from examples.exp36_probe_adapt import MIN_FILLS, PROBE, SPLITS, U_REMOVE, fills
from examples.exp_toolqa import holm, sign_test
from vgc.benchmarks import load_tasks

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs_heldout"
OUT = ROOT / "runs/analysis"
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0")


def main():
    tasks = {t.id: t for t in load_tasks("bfcl", ROOT / "data_heldout")}
    rng, rows, adapt, notes = random.Random(0), [], [], []
    for model in MODELS:
        table, replies = {}, {}
        for file in sorted((RUNS / "baselines" / model / "bfcl").glob("*.jsonl")):
            data = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
            table[file.stem] = {r["id"]: (bool(r["arguments"]), r["schema_tokens"]) for r in data}
            if file.stem == "none":
                replies = {r["id"]: r["reply"] for r in data}
        ids = sorted(table["none"])
        assert all(set(v) == set(ids) for v in table.values())
        acc = lambda c, s=ids: sum(table[c][i][0] for i in s) / len(s)
        saving = lambda c, s=ids: 1 - sum(table[c][i][1] for i in s) / sum(table["none"][i][1] for i in s)
        group = []
        for c in table:
            if c == "none":
                continue
            gained = sum(table[c][i][0] and not table["none"][i][0] for i in ids)
            lost = sum(table["none"][i][0] and not table[c][i][0] for i in ids)
            group.append({"model": model, "condition": c, "n": len(ids), "accuracy": round(acc(c), 4),
                          "delta_vs_none": round(acc(c) - acc("none"), 4), "schema_saving": round(saving(c), 4),
                          "gained": gained, "lost": lost, "p": sign_test(gained, lost)})
        for g, p in zip(group, holm([g["p"] for g in group])):
            g["p"], g["p_holm"] = round(g["p"], 4), round(p, 4)
        rows.append({"model": model, "condition": "none", "n": len(ids), "accuracy": round(acc("none"), 4),
                     "delta_vs_none": 0.0, "schema_saving": 0.0, "gained": 0, "lost": 0, "p": "", "p_holm": ""})
        rows += sorted(group, key=lambda g: g["schema_saving"])

        per_task = {i: fills("bfcl", tasks[i], replies[i]) for i in ids}
        default, remove = "vgc_kind_b_fmt", "vgc_kind_b_rmopt"

        def decide(sample):
            total, bad = sum(per_task[i][0] for i in sample), sum(per_task[i][1] for i in sample)
            return remove if total >= MIN_FILLS and bad / total > U_REMOVE else default

        total, bad = sum(v[0] for v in per_task.values()), sum(v[1] for v in per_task.values())
        base = [c for c in table if family(c) == "base"]
        res, picks = {k: [] for k in ("probe", "labelled_rule", "baselines_tuned", "vgc_kind_b")}, {}
        for _ in range(SPLITS):
            sample = rng.sample(ids, PROBE)
            held = set(sample)
            test = [i for i in ids if i not in held]
            score = lambda c: (acc(c, test) - acc("none", test), saving(c, test))
            c = decide(sample)
            picks[c] = picks.get(c, 0) + 1
            res["probe"].append(score(c))
            res["labelled_rule"].append(score(pick_adapt(table, sample)))
            res["baselines_tuned"].append(score(pick(table, sample, base, "acc")))
            res["vgc_kind_b"].append(score("vgc_kind_b"))
        row = {"model": model, "optional_fills": total, "u_ungrounded": round(bad / total, 3) if total else "",
               "chosen_on_all_tasks": decide(ids), "remove_chosen": round(picks.get(remove, 0) / SPLITS, 3)}
        for k, values in res.items():
            row[f"{k}_delta"] = round(st.mean(v[0] for v in values), 4)
            row[f"{k}_saved"] = round(st.mean(v[1] for v in values), 4)
        adapt.append(row)
        for flag in (True, False):
            g = [i for i in ids if (per_task[i][1] > 0) == flag]
            if g:
                gained = sum(table[remove][i][0] and not table[default][i][0] for i in g)
                lost = sum(table[default][i][0] and not table[remove][i][0] for i in g)
                notes.append(f"- {model.split('_')[0]}: vanilla reply {'held' if flag else 'did not hold'} an ungrounded "
                             f"optional value on {len(g)} tasks; removing optional properties there: {gained} gained, "
                             f"{lost} lost ({(gained - lost) / len(g):+.3f} per task).")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in (("exp26_heldout.csv", rows), ("exp26_adapt.csv", adapt)):
        with (OUT / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    lines = ["# Exp 26: held-out catalogue (BFCL v3 live_simple + live_multiple), argument accuracy", "",
             "| model | condition | accuracy | Δ vs none | schema saving | +/− | Holm p |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['model'].split('_')[0]} | {r['condition']} | {r['accuracy']:.3f} | {r['delta_vs_none']:+.3f} | "
                     f"{r['schema_saving']:.1%} | {r['gained']}/{r['lost']} | {r['p_holm']} |")
    lines += ["", "## VGC-Adapt, frozen rules (mean over 500 splits; accuracy change vs none and saving on the tasks outside the 50)", "",
              "| model | optional fills | u | chosen on all tasks | remove chosen | probe | labelled rule | fixed vgc_kind_b | baselines tuned on 50 labels |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in adapt:
        cell = lambda k: f"{r[k + '_delta']:+.3f} / {r[k + '_saved']:.1%}"
        lines.append(f"| {r['model'].split('_')[0]} | {r['optional_fills']} | {r['u_ungrounded']} | {r['chosen_on_all_tasks']} | "
                     f"{r['remove_chosen']:.0%} | {cell('probe')} | {cell('labelled_rule')} | {cell('vgc_kind_b')} | {cell('baselines_tuned')} |")
    lines += ["", *notes, ""]
    (OUT / "exp26_heldout.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
