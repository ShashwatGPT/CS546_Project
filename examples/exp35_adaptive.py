"""Exp 35: VGC-Adapt (calibrated). One paradigm, knobs set per deployment from a small labelled calibration set.

No model calls: replays the per-task rows already in runs/baselines/<model>/<dataset>/<condition>.jsonl.

The knobs are the existing VGC settings (which kinds may be deleted and at which τ, what happens to optional
properties, format-span protection). For a deployment (model x dataset), n calibration tasks are drawn at random;
the setting is chosen on them and scored on the remaining tasks. Two selection rules:

    acc     highest calibration accuracy; ties go to the larger saving
    save    largest saving among settings whose calibration accuracy is at least vanilla's minus EPS (else vanilla)

The same rules are applied to the baseline family (first-k, last-k, LLMLingua-2, Selective-Context, EASYTOOL, EASYTOOL
+ last-k, no descriptions), so the comparison is tuned-against-tuned. Controls (random, lowest-score-first), opaque
names, history-aware, transferred, alternative-judge and retrieval conditions are in neither family. 500 random
splits; test accuracy is reported as the difference from vanilla on the same test tasks.

VGC-Adapt (the proposed form, family `adapt`): one default and one knob. The default is kind-aware VGC with
format-span protection (vgc_kind_b_fmt; vgc_kind_b where a dataset has no parameters). The knob is the
optional-property policy: keep (default), slim (delete their descriptions) or remove. A non-default policy is taken
only if its calibration accuracy beats the default's by at least MARGIN; otherwise the default stays. `prior` sets
the same knob with no labels, from one schema feature: remove when the catalogue has more optional than required
parameters per tool, else keep (the threshold was read off these datasets, so `prior` is in-sample here).

    python3 examples/exp35_adaptive.py   ->  runs/analysis/exp35_adaptive.csv, .md
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
import random
import statistics as st

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
OURS = ("vgc@", "vgc_text@", "vgc_kind_", "vgc_keepstruct@", "vgcs_", "vgccee@", "vgc_greedy@", "vgc_ll@", "vgc_lld@")
BASE = ("first@", "last@", "llmlingua2@", "selective_context@", "easytool", "no_desc")
EPS, SPLITS, SIZES = 0.01, 500, (50, 100)
MARGIN = 0.02
KNOB = ("vgc_kind_b_slimopt", "vgc_kind_b_rmopt")
OPTIONAL_HEAVY = {"metatool": False, "bfcl": False, "rotbench": True, "rotbench_noisy": True}  # optional > required per tool


def family(condition):
    if condition.startswith(OURS):
        return "ours"
    if condition.startswith(BASE):
        return "base"
    return None


def load(model, dataset):
    """{condition: {task id: (correct, schema tokens)}} for conditions covering every task of `none`."""
    folder, out = RUNS / "baselines" / model / dataset, {}
    for file in sorted(folder.glob("*.jsonl")):
        condition = file.name[:-len(".jsonl")]
        if condition != "none" and family(condition) is None:
            continue
        rows = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
        out[condition] = {r["id"]: (bool(r.get(MAIN[dataset])), r["schema_tokens"]) for r in rows}
    ids = set(out["none"])
    return {c: v for c, v in out.items() if set(v) == ids}, sorted(ids)


def pick(table, calib, candidates, rule):
    acc = lambda c: sum(table[c][i][0] for i in calib) / len(calib)
    tok = lambda c: sum(table[c][i][1] for i in calib)
    if rule == "acc":
        return max(candidates + ["none"], key=lambda c: (acc(c), -tok(c)))
    ok = [c for c in candidates if acc(c) >= acc("none") - EPS]
    return min(ok, key=tok) if ok else "none"


def pick_adapt(table, calib):
    default = "vgc_kind_b_fmt" if "vgc_kind_b_fmt" in table else "vgc_kind_b"
    acc = lambda c: sum(table[c][i][0] for i in calib) / len(calib)
    options = [c for c in KNOB if c in table and acc(c) >= acc(default) + MARGIN]
    return max(options, key=acc) if options else default


def main():
    rng, rows = random.Random(0), []
    for dataset in MAIN:
        for model in MODELS:
            table, ids = load(model, dataset)
            fams = {f: [c for c in table if family(c) == f] for f in ("ours", "base")}
            fixed = "vgc_kind_b" if "vgc_kind_b" in table else None
            for n in SIZES:
                if n * 2 > len(ids):
                    continue
                res = {(f, r): [] for f in fams for r in ("acc", "save")}
                res[("fixed", "-")] = []
                res[("adapt", "knob")] = []
                res[("prior", "feature")] = []
                picks = {k: {} for k in res}
                for _ in range(SPLITS):
                    calib = rng.sample(ids, n)
                    held = set(calib)
                    test = [i for i in ids if i not in held]
                    base_acc = sum(table["none"][i][0] for i in test) / len(test)
                    base_tok = sum(table["none"][i][1] for i in test)
                    score = lambda c: (sum(table[c][i][0] for i in test) / len(test) - base_acc,
                                       1 - sum(table[c][i][1] for i in test) / base_tok)
                    for (f, r) in res:
                        if f == "adapt":
                            c = pick_adapt(table, calib)
                        elif f == "prior":
                            c = ("vgc_kind_b_rmopt" if OPTIONAL_HEAVY[dataset] and "vgc_kind_b_rmopt" in table
                                 else "vgc_kind_b_fmt" if "vgc_kind_b_fmt" in table else "vgc_kind_b")
                        else:
                            c = fixed if f == "fixed" else pick(table, calib, fams[f], r)
                        if c is None:
                            continue
                        res[(f, r)].append(score(c))
                        picks[(f, r)][c] = picks[(f, r)].get(c, 0) + 1
                for (f, r), values in res.items():
                    if not values:
                        continue
                    top = sorted(picks[(f, r)].items(), key=lambda kv: -kv[1])[:3]
                    rows.append({"dataset": dataset, "model": model, "calibration_tasks": n, "family": f, "rule": r,
                                 "candidates": len(fams.get(f, [1])),
                                 "test_delta": round(st.mean(v[0] for v in values), 4),
                                 "test_delta_p05": round(sorted(v[0] for v in values)[len(values) // 20], 4),
                                 "test_saving": round(st.mean(v[1] for v in values), 4),
                                 "most_picked": "; ".join(f"{c} {k / SPLITS:.0%}" for c, k in top)})
    out = RUNS / "analysis"
    with (out / "exp35_adaptive.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Exp 35: VGC-Adapt (calibrated), replayed from stored rows", "",
             f"{SPLITS} random splits; EPS {EPS}; test_delta is accuracy minus vanilla on the test tasks.", ""]
    for n in SIZES:
        for rule in ("acc", "save"):
            lines += [f"## {n} calibration tasks, rule `{rule}` (mean over the 5 models)", "",
                      "| dataset | VGC-Adapt (1 knob): delta | saved | feature prior: delta | saved | all VGC variants: delta | saved | baselines: delta | saved | fixed vgc_kind_b: delta | saved |",
                      "|---|---|---|---|---|---|---|---|---|---|---|"]
            for dataset in MAIN:
                def cell(f, r, k, form):
                    found = [x[k] for x in rows if x["dataset"] == dataset and x["family"] == f and x["rule"] == r
                             and x["calibration_tasks"] == n]
                    return format(st.mean(found), form) if found else "n/a"
                lines.append(f"| {dataset} | {cell('adapt', 'knob', 'test_delta', '+.3f')} | {cell('adapt', 'knob', 'test_saving', '.1%')} | "
                             f"{cell('prior', 'feature', 'test_delta', '+.3f')} | {cell('prior', 'feature', 'test_saving', '.1%')} | "
                             f"{cell('ours', rule, 'test_delta', '+.3f')} | {cell('ours', rule, 'test_saving', '.1%')} | "
                             f"{cell('base', rule, 'test_delta', '+.3f')} | {cell('base', rule, 'test_saving', '.1%')} | "
                             f"{cell('fixed', '-', 'test_delta', '+.3f')} | {cell('fixed', '-', 'test_saving', '.1%')} |")
            lines.append("")
    (out / "exp35_adaptive.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
