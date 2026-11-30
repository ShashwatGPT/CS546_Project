"""Exp 43, 44, 45, 49 (HANDOFF section 3c): accuracy and saving of the new conditions, from the stored rows.

No model calls. For every (experiment, model, dataset) whose new-condition files are complete (same task ids as
`none`), it reports accuracy, schema-token saving against `none`, and the paired change against `none` (exact
two-sided sign test on discordant tasks, Holm over the new conditions of one experiment x model x dataset). Each
experiment also gets a paired comparison against the reference condition it is meant to beat or match (column
`ref`). Reference conditions (existing runs) are listed for context. Missing units are listed as pending, so the
script can be re-run as more results land.

    Exp 43  MetaTool, neighbour-conditioned rewrite of distinguishing text: nbr_rewrite (ref none),
            dense5_nbr_rewrite (ref dense5), dense10_nbr_rewrite (ref dense10)
    Exp 44  Exp 39 criterion as a deletion rule: vgc_crit (ref vgc_kind_b), BFCL and the held-out catalogue
    Exp 45  within-family transfer of a larger model's compressed schemas: x<src>_vgc08 (ref the model's own vgc@0.8),
            x<src>_kindb (ref its own vgc_kind_b)
    Exp 49  VGC-Adapt as a curve over the parameter-description threshold: adapt_t* (ref vgc_kind_b)

    python3 examples/exp43_49_eval.py   ->  runs/analysis/exp43_49_eval.csv, .md
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.exp_toolqa import holm, sign_test

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/analysis"
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
SHORT = {"qwen2.5_7b-instruct-q8_0": "Qwen 7B", "llama3.1_8b-instruct-q8_0": "Llama 8B",
         "qwen2.5_14b-instruct-q8_0": "Qwen 14B", "qwen2.5_32b-instruct-q8_0": "Qwen 32B",
         "llama3.3_70b-instruct-q4_K_M": "Llama 70B"}
TAUS = ("adapt_t095", "adapt_t09", "adapt_t08", "adapt_t07", "adapt_t05")
CONTEXT = ("vgc@0.8", "vgc_kind_b", "vgc_kind_b_fmt", "vgc_kind_b_rmopt")

# experiment -> list of (runs root, datasets, models, {new condition: reference condition}, context conditions)
PLAN = {
    "43": [("runs", ("metatool",), ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0"),
            {"nbr_rewrite": "none", "dense5_nbr_rewrite": "dense5", "dense10_nbr_rewrite": "dense10"},
            ("dense5", "dense10", "vgc@0.8", "vgc_kind_b", "dense5_vgc_kind_b", "dense10_vgc_kind_b"))],
    "44": [("runs", ("bfcl",), MODELS, {"vgc_crit": "vgc_kind_b"}, CONTEXT),
           ("runs_heldout", ("bfcl",), ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0"),
            {"vgc_crit": "vgc_kind_b"}, CONTEXT)],
    "45": [("runs", ("bfcl",), ("qwen2.5_7b-instruct-q8_0",),
            {"xq14_vgc08": "vgc@0.8", "xq14_kindb": "vgc_kind_b", "xq32_vgc08": "vgc@0.8", "xq32_kindb": "vgc_kind_b"},
            ("vgc@0.8", "vgc_kind_b", "xfer_vgc@0.8")),
           ("runs", ("bfcl",), ("llama3.1_8b-instruct-q8_0",),
            {"xl70_vgc08": "vgc@0.8", "xl70_kindb": "vgc_kind_b"}, ("vgc@0.8", "vgc_kind_b", "xfer_vgc@0.8"))],
    "49": [("runs", ("bfcl", "rotbench", "rotbench_noisy"), MODELS, {t: "vgc_kind_b" for t in TAUS}, CONTEXT)],
}


def load(path, metric):
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {r["id"]: (bool(r.get(metric)), r["schema_tokens"]) for r in rows}


def paired(a, b, ids):
    gained = sum(a[i][0] and not b[i][0] for i in ids)
    lost = sum(b[i][0] and not a[i][0] for i in ids)
    return gained, lost, sign_test(gained, lost)


def main():
    rows, pending = [], []
    for exp, units in PLAN.items():
        for root, datasets, models, new, context in units:
            for model in models:
                for dataset in datasets:
                    folder = ROOT / root / "baselines" / model / dataset
                    if not (folder / "none.jsonl").exists():
                        pending.append((exp, root, model, dataset, "no none.jsonl"))
                        continue
                    base = load(folder / "none.jsonl", MAIN[dataset])
                    ids = sorted(base)
                    tok0 = sum(base[i][1] for i in ids)
                    table, missing = {}, []
                    for c in list(new) + [x for x in context if x not in new]:
                        f = folder / f"{c}.jsonl"
                        if f.exists():
                            t = load(f, MAIN[dataset])
                            if set(t) == set(ids):
                                table[c] = t
                                continue
                        if c in new:
                            missing.append(c)
                    if missing:
                        pending.append((exp, root, model, dataset, " ".join(missing)))
                    present = [c for c in new if c in table]
                    if not present:
                        continue
                    acc = lambda c: sum(table[c][i][0] for i in ids) / len(ids)
                    p_none = {c: paired(table[c], base, ids) for c in present}
                    holm_none = dict(zip(present, holm([p_none[c][2] for c in present])))
                    a0 = sum(base[i][0] for i in ids) / len(ids)
                    group = []
                    for c in present + [x for x in context if x in table and x not in new]:
                        g, l, p = paired(table[c], base, ids)
                        ref = new.get(c)
                        rg = rl = rp = ""
                        if ref and (ref == "none" or ref in table):
                            rt = base if ref == "none" else table[ref]
                            rg, rl, rp = paired(table[c], rt, ids)
                        group.append({
                            "exp": exp, "catalogue": "held-out" if root == "runs_heldout" else "main",
                            "model": model, "dataset": dataset, "condition": c,
                            "role": "new" if c in new else "context", "n": len(ids),
                            "accuracy": round(acc(c), 4), "none_accuracy": round(a0, 4),
                            "delta_vs_none": round(acc(c) - a0, 4),
                            "schema_saving": round(1 - sum(table[c][i][1] for i in ids) / tok0, 4),
                            "gained": g, "lost": l, "p": round(p, 4),
                            "p_holm": round(holm_none[c], 4) if c in holm_none else "",
                            "ref": ref or "",
                            "ref_accuracy": round(a0 if ref == "none" else acc(ref), 4) if rg != "" else "",
                            "ref_saving": (round(1 - sum(table[ref][i][1] for i in ids) / tok0, 4)
                                           if rg != "" and ref != "none" else (0.0 if ref == "none" else "")),
                            "gained_vs_ref": rg, "lost_vs_ref": rl,
                            "p_vs_ref": round(rp, 4) if rp != "" else ""})
                    rows += group
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "exp43_49_eval.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    titles = {"43": "Exp 43: neighbour-conditioned rewrite (MetaTool, selection accuracy)",
              "44": "Exp 44: vgc_crit, the Exp 39 criterion as a deletion rule (BFCL, argument accuracy)",
              "45": "Exp 45: within-family transfer of compressed schemas (BFCL, argument accuracy)",
              "49": "Exp 49: VGC-Adapt threshold curve (adapt_t*)"}
    lines = ["# Exp 43, 44, 45, 49: evaluation of the new conditions", "",
             "Generated by `python3 examples/exp43_49_eval.py` from the stored rows (no model calls). "
             "Δ is accuracy minus `none` on the same tasks; saving is schema tokens saved against `none`. "
             "g/l = tasks gained/lost (paired); p = exact sign test; Holm over the new conditions of one "
             "experiment x model x dataset. `vs ref` is the paired comparison with the condition each new arm is "
             "meant to match or beat.", ""]
    for exp, title in titles.items():
        lines += [f"## {title}", ""]
        sub = [r for r in rows if r["exp"] == exp]
        if not sub:
            lines += ["No complete results yet.", ""]
        keys = sorted({(r["catalogue"], r["model"], r["dataset"]) for r in sub},
                      key=lambda k: (k[0], MODELS.index(k[1]), list(MAIN).index(k[2])))
        for cat, model, dataset in keys:
            lines += [f"### {SHORT[model]}, {dataset}{' (held-out catalogue)' if cat == 'held-out' else ''}, "
                      f"none = {next(r['none_accuracy'] for r in sub if r['model'] == model and r['dataset'] == dataset and r['catalogue'] == cat):.3f}", "",
                      "| condition | acc | Δ vs none | saving | g/l vs none | p (Holm) | ref | ref acc | ref saving | g/l vs ref | p vs ref |",
                      "|---|---|---|---|---|---|---|---|---|---|---|"]
            for r in sub:
                if (r["catalogue"], r["model"], r["dataset"]) != (cat, model, dataset):
                    continue
                name = f"**{r['condition']}**" if r["role"] == "new" else r["condition"]
                ph = f"{r['p']:.3f} ({r['p_holm']:.3f})" if r["p_holm"] != "" else f"{r['p']:.3f}"
                ref = (f"| {r['ref']} | {r['ref_accuracy']:.3f} | {r['ref_saving']:.1%} | "
                       f"{r['gained_vs_ref']}/{r['lost_vs_ref']} | {r['p_vs_ref']:.3f} |") if r["gained_vs_ref"] != "" \
                    else "| | | | | |"
                lines.append(f"| {name} | {r['accuracy']:.3f} | {r['delta_vs_none']:+.3f} | {r['schema_saving']:.1%} | "
                             f"{r['gained']}/{r['lost']} | {ph} {ref}")
            lines.append("")
    lines += ["## Pending (new-condition files missing or incomplete)", "",
              "| exp | catalogue | model | dataset | missing |", "|---|---|---|---|---|"]
    lines += [f"| {e} | {'held-out' if r == 'runs_heldout' else 'main'} | {SHORT[m]} | {d} | {c} |"
              for e, r, m, d, c in pending]
    (OUT / "exp43_49_eval.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
