"""Exp 39 (2026-11-30, no model calls): can "structure is fragile" be found from the data instead of a kind list?

AnalysisVGC Section 4 protects enums, defaults and optional properties by a hand-written rule (kind-aware VGC). This
asks whether one criterion, measured per atom, explains which atoms hurt when deleted:

  constrains  the atom pins down an argument value the task's gold call uses: an enum or enum value that contains a
              gold value, a default equal to one, an optional property the gold call fills, or description text
              that quotes a gold value
  format      the atom's text states a value format ("e.g.", "format", dates, units, "%", ...)
  constrains_self  the same, with the values the model itself passed in its uncompressed calls instead of the gold
              call: label-free, so it could be estimated on unlabelled requests like VGC-Adapt's probe
  invites     (RoTBench) how often, with the full schema, the model fills this optional property although the gold
              call for that action lacks it: the property invites an ungrounded value (Exp 1's over-fill, per key)

Per-atom harm is Exp 5's estimator: E18's random-deletion seeds delete an atom in some seeds and keep it in others at
the same tau and on the same tasks, so harm = flip rate when deleted minus when kept (> 0: deleting it hurts).

Reports, per dataset and model: harm by kind; harm by `constrains` within kind (bootstrap CI over tools); the harm and
size of what two rules would delete (kind-aware: every non-structural atom; criterion: every atom with
constrains = 0); enum/default rebuild scores against harm; and, on RoTBench, harm against `invites`.

    python3 examples/exp39_structure.py  ->  runs/analysis/exp39_atoms.csv, exp39_structure.csv, exp39_structure.md
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_tier1 import ordered_deletion
from examples.e18_paired import MAIN, RUNS, load_rows
from examples.score_vgc import atom_from, read_lines
from vgc import ToolSchema, ToolSchemaAtomizer, stats
from vgc.benchmarks import load_tasks, rotbench_action
from vgc.core import is_within

ROOT = Path(__file__).resolve().parent.parent
DATASETS = ("bfcl", "rotbench", "rotbench_noisy")
TAUS, SEEDS = ("0.95", "0.8", "0.5"), (0, 1, 2)
STRUCT = {"enum", "enum_value", "default", "optional_property"}
TEXT = {"description", "description_sentence", "param_description", "param_description_sentence"}
FORMAT = re.compile(r"(e\.g\.|for example|format|such as|in the form|yyyy|mm/dd|dd/mm|\b\d{4}-\d{2}\b|%|\bunits?\b|"
                    r"celsius|fahrenheit|\bkm\b|\bmiles?\b|iso\b|\bseconds?\b|\bminutes?\b)", re.I)
BOOT = 2000


def value_at(tool: dict, atom):
    node, path = tool, list(atom.path)
    if atom.span is not None:                      # a sentence: the parent text sliced by span
        path = path[:-1]
    for p in path:
        node = node[p] if isinstance(node, dict) else node[p]
    if atom.span is not None:
        return node[atom.span[0]:atom.span[1]]
    return node


def prop_of(atom):
    p = atom.path
    return p[2] if len(p) > 2 and p[0] == "parameters" and p[1] == "properties" else None


def norm(v):
    return str(v).strip().lower()


def gold_values(task, name):
    """{param: set of normalised gold values} for calls to tool `name` in the task's gold answer."""
    out = defaultdict(set)
    if task.dataset == "bfcl":
        for call in task.gold:
            for args in (call.get(name),) if name in call else ():
                for k, vals in (args or {}).items():
                    for v in vals if isinstance(vals, list) else [vals]:
                        if norm(v) not in ("", "none"):
                            out[k].add(norm(v))
    else:
        for ans in task.gold:
            action, args = rotbench_action(ans)
            if action == name and args:
                for k, v in args.items():
                    if norm(v) not in ("", "none"):
                        out[k].add(norm(v))
    return out


def self_values(reply, dataset, name):
    """{param: set of values} the model itself passed to tool `name` with the full schema (no labels needed)."""
    out = defaultdict(set)
    if dataset == "bfcl":
        try:
            calls = json.loads(reply or "")
        except (ValueError, TypeError):
            return out
        for c in calls if isinstance(calls, list) else [calls]:
            if isinstance(c, dict) and c.get("name") == name and isinstance(c.get("arguments"), dict):
                for k, v in c["arguments"].items():
                    for x in v if isinstance(v, list) else [v]:
                        if norm(x) not in ("", "none"):
                            out[k].add(norm(x))
    else:
        action, args = rotbench_action(reply or "")
        if action == name and args:
            for k, v in args.items():
                if norm(v) not in ("", "none"):
                    out[k].add(norm(v))
    return out


def gold_keys(task, name):
    keys = []
    for ans in task.gold:
        action, args = rotbench_action(ans)
        if action == name and args is not None:
            keys.append(set(args))
    return keys


def features(tool, atom, gv):
    val = value_at(tool, atom)
    prop = prop_of(atom)
    k = atom.kind
    if k in ("enum", "enum_value"):
        vals = val if isinstance(val, list) else [val]
        con = any(norm(v) in gv.get(prop, set()) for v in vals)
    elif k == "default":
        con = norm(val) in gv.get(prop, set())
    elif k == "optional_property":
        con = bool(gv.get(prop))
    else:
        text = norm(val)
        pool = gv.get(prop, set()) if prop else {v for s in gv.values() for v in s}
        con = any(len(v) >= 2 and v in text for v in pool)
    text = val if isinstance(val, str) else json.dumps(val)
    return int(con), int(bool(FORMAT.search(text))) if k in TEXT else 0, len(text)


def atom_harms(model, dataset, tasks, atomizer, extra, scores):
    """Exp 5's per-atom harm, with the atom, its tool and its tasks."""
    metric = MAIN[dataset]
    conds = [f"random@{t}_s{s}" for t in TAUS for s in SEEDS]
    rows = {c: load_rows(RUNS, model, dataset, c) for c in ["none"] + conds}
    if any(v is None for v in rows.values()):
        return [], rows
    from examples.exp5_atom_harm import gold_names
    tool_tasks, tool_of = defaultdict(list), {}
    for t in tasks:
        if t.id not in rows["none"] or any(t.id not in rows[c] for c in conds):
            continue
        for tool in t.tools:
            if tool.get("name") in gold_names(t):
                fp = ToolSchema(tool).fingerprint()
                tool_tasks[fp].append(t)
                tool_of[fp] = tool
    out = []
    for fp, ts in tool_tasks.items():
        if fp not in scores:
            continue
        s = scores[fp]
        atoms = list(s)
        schema = ToolSchema(tool_of[fp])
        deleted = {}
        for seed in SEEDS:
            order = sorted(s, key=lambda a: (repr(a.path), a.kind))
            random.Random(f"{seed}:{fp}").shuffle(order)
            seq = [(atomizer.delete(schema, ordered_deletion(atoms, order, k)).to_dict(), ordered_deletion(atoms, order, k))
                   for k in range(len(order) + 1)]
            for tau in TAUS:
                target = extra[f"random@{tau}_s{seed}"].get(fp)
                match = next((d for sch, d in seq if sch == target), None)
                if match is not None:
                    deleted[(tau, seed)] = {a for a in atoms if any(a == d or is_within(a.path, d.path) for d in match)}
        ids = [t.id for t in ts]
        y = {c: sum(float(bool(rows["none"][i][metric])) - float(bool(rows[c][i][metric])) for i in ids) / len(ids)
             for c in conds}
        tool = tool_of[fp]
        gv = defaultdict(set)
        for t in ts:
            for k, v in gold_values(t, tool["name"]).items():
                gv[k] |= v
        sv = defaultdict(set)
        for t in ts:
            for k, v in self_values(rows["none"][t.id].get("reply"), dataset, tool["name"]).items():
                sv[k] |= v
        for a in atoms:
            parts = []
            for tau in TAUS:
                dl = [x for x in SEEDS if (tau, x) in deleted and a in deleted[(tau, x)]]
                kp = [x for x in SEEDS if (tau, x) in deleted and a not in deleted[(tau, x)]]
                if dl and kp:
                    parts.append(sum(y[f"random@{tau}_s{x}"] for x in dl) / len(dl)
                                 - sum(y[f"random@{tau}_s{x}"] for x in kp) / len(kp))
            if not parts:
                continue
            con, fmt, size = features(tool, a, gv)
            con_self = features(tool, a, sv)[0]
            out.append({"fp": fp, "tool": tool["name"], "atom": a, "kind": a.kind, "score": s[a],
                        "harm": sum(parts) / len(parts), "constrains": con, "constrains_self": con_self, "format": fmt, "chars": size,
                        "tasks": ts, "prop": prop_of(a)})
    return out, rows


def invites(rec, rows):
    """Share of the tool's tasks where `none` fills this property although the gold call lacks it."""
    name, prop, n, hit = rec["tool"], rec["prop"], 0, 0
    for t in rec["tasks"]:
        action, args = rotbench_action(rows["none"][t.id].get("reply") or "")
        keys = gold_keys(t, name)
        if action != name or not args or not keys:
            continue
        n += 1
        hit += int(prop in args and all(prop not in k for k in keys))
    return hit / n if n else None


def boot_diff(recs, pred, field="harm"):
    """Mean harm where pred is true minus where false, with a 95% bootstrap interval over tools."""
    by = defaultdict(list)
    for r in recs:
        by[r["fp"]].append(r)
    tools = list(by)

    def diff(sample):
        a = [r[field] for r in sample if pred(r)]
        b = [r[field] for r in sample if not pred(r)]
        return (sum(a) / len(a) - sum(b) / len(b)) if a and b else None
    d0 = diff(recs)
    rng, bs = random.Random(0), []
    for _ in range(BOOT):
        smp = [r for _ in tools for r in by[tools[rng.randrange(len(tools))]]]
        d = diff(smp)
        if d is not None:
            bs.append(d)
    bs.sort()
    if d0 is None or not bs:
        return d0, None, None, None
    p = min(1.0, 2 * min(sum(b <= 0 for b in bs), sum(b >= 0 for b in bs)) / len(bs))
    return d0, bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1], max(p, 1 / len(bs))


def main():
    atomizer = ToolSchemaAtomizer()
    atoms_out, summ = [], []
    models = sorted(p.name for p in (RUNS / "vgc").iterdir() if (p / "compressed_tools_extra.json").exists())
    tasks_by = {d: load_tasks(d, ROOT / "data") for d in DATASETS}
    md = ["# Exp 39: is \"structure\" discoverable? Per-atom harm against what the atom constrains", "",
          "harm = Exp 5's per-atom estimate (flip rate when E18's random seeds delete the atom minus when they keep it; "
          "> 0 hurts). constrains = the atom pins down a value the gold call uses. CIs: bootstrap over tools.", ""]
    for model in models:
        extra = json.loads((RUNS / "vgc" / model / "compressed_tools_extra.json").read_text(encoding="utf-8"))
        if any(f"random@{t}_s{s}" not in extra for t in TAUS for s in SEEDS):
            continue
        scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                  for r in read_lines(RUNS / "vgc" / model / "scores.jsonl")}
        for dataset in DATASETS:
            recs, rows = atom_harms(model, dataset, tasks_by[dataset], atomizer, extra, scores)
            if len(recs) < 20:
                continue
            short = model.split("-instruct")[0]
            md += [f"## {short}, {dataset} ({len(recs)} atoms, {len({r['fp'] for r in recs})} tools)", "",
                   "| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |",
                   "|---|---|---|---|---|---|"]
            kinds = sorted({r["kind"] for r in recs})
            for k in kinds:
                rk = [r for r in recs if r["kind"] == k]
                d, lo, hi, p = boot_diff(rk, lambda r: r["constrains"] == 1)
                ci = f"{d:+.3f} [{lo:+.3f}, {hi:+.3f}]" if lo is not None else "—"
                md.append(f"| {k} | {len(rk)} | {sum(r['score'] for r in rk) / len(rk):.2f} | "
                          f"{sum(r['harm'] for r in rk) / len(rk):+.4f} | {sum(r['constrains'] for r in rk) / len(rk):.2f} | {ci} |")
                summ.append({"model": short, "dataset": dataset, "test": "by_kind", "group": k, "n": len(rk),
                             "mean_score": sum(r['score'] for r in rk) / len(rk), "mean_harm": sum(r['harm'] for r in rk) / len(rk),
                             "share_constrains": sum(r['constrains'] for r in rk) / len(rk),
                             "diff": d, "ci_lo": lo, "ci_hi": hi, "p": p})
            d, lo, hi, p = boot_diff(recs, lambda r: r["constrains"] == 1)
            summ.append({"model": short, "dataset": dataset, "test": "constrains_pooled", "group": "all", "n": len(recs),
                         "diff": d, "ci_lo": lo, "ci_hi": hi, "p": p})
            d2, lo2, hi2, p2 = boot_diff(recs, lambda r: r["kind"] in STRUCT)
            summ.append({"model": short, "dataset": dataset, "test": "structural_pooled", "group": "all", "n": len(recs),
                         "diff": d2, "ci_lo": lo2, "ci_hi": hi2, "p": p2})
            tx = [r for r in recs if r["kind"] in TEXT]
            d3, lo3, hi3, p3 = boot_diff(tx, lambda r: r["format"] == 1)
            summ.append({"model": short, "dataset": dataset, "test": "format_in_text", "group": "text", "n": len(tx),
                         "diff": d3, "ci_lo": lo3, "ci_hi": hi3, "p": p3})
            f = lambda v: "—" if v is None else f"{v:+.3f}"
            md += ["", f"- Pooled: constrains − not {f(d)} [{f(lo)}, {f(hi)}]; structural kinds − text {f(d2)} [{f(lo2)}, {f(hi2)}]; "
                       f"text with a format cue − without {f(d3)} [{f(lo3)}, {f(hi3)}]."]
            # two deletion rules over the same atoms: what each would delete, its total harm and size
            d5, lo5, hi5, p5 = boot_diff(recs, lambda r: r["constrains_self"] == 1)
            summ.append({"model": short, "dataset": dataset, "test": "constrains_self_pooled", "group": "all", "n": len(recs),
                         "diff": d5, "ci_lo": lo5, "ci_hi": hi5, "p": p5})
            agree = sum(r["constrains"] == r["constrains_self"] for r in recs) / len(recs)
            md.append(f"- Label-free version (values from the model's own uncompressed calls): constrains_self − not {f(d5)} [{f(lo5)}, {f(hi5)}]; agrees with the gold version on {agree:.0%} of atoms.")
            for name, rule in (("kind-aware (delete all non-structural)", lambda r: r["kind"] not in STRUCT),
                               ("criterion, gold (delete all with constrains = 0)", lambda r: r["constrains"] == 0),
                               ("criterion, label-free (delete all with constrains_self = 0)", lambda r: r["constrains_self"] == 0)):
                dl = [r for r in recs if rule(r)]
                h, c = sum(r["harm"] for r in dl), sum(r["chars"] for r in dl)
                md.append(f"- Rule {name}: deletes {len(dl)} atoms, {c} chars, summed harm {h:+.3f}, "
                          f"harm per 1,000 chars {1000 * h / c if c else 0:+.3f}.")
                summ.append({"model": short, "dataset": dataset, "test": "rule", "group": name, "n": len(dl),
                             "mean_harm": h / len(dl) if dl else None, "diff": h, "chars": c})
            val = [r for r in recs if r["kind"] in ("enum", "enum_value", "default")]
            if val:
                hi_s = [r for r in val if r["score"] >= 0.8]
                md.append(f"- Value atoms (enum, enum value, default): {len(val)}; {len(hi_s)} score ≥ 0.8 "
                          f"(exact-match judge, so these were rebuilt literally); their mean harm "
                          f"{(sum(r['harm'] for r in hi_s) / len(hi_s)) if hi_s else float('nan'):+.4f} "
                          f"vs {(sum(r['harm'] for r in val if r['score'] < 0.8) / max(1, len([r for r in val if r['score'] < 0.8]))):+.4f} below 0.8.")
                summ.append({"model": short, "dataset": dataset, "test": "value_atoms_high_score", "group": "score>=0.8",
                             "n": len(hi_s), "mean_harm": (sum(r['harm'] for r in hi_s) / len(hi_s)) if hi_s else None})
            if dataset != "bfcl":
                opt = [r for r in recs if r["kind"] == "optional_property"]
                for r in opt:
                    r["invites"] = invites(r, rows)
                opt = [r for r in opt if r["invites"] is not None]
                if len(opt) >= 5:
                    rho = stats.spearman([r["invites"] for r in opt], [r["harm"] for r in opt])
                    d4, lo4, hi4, p4 = boot_diff(opt, lambda r: r["invites"] > 0)
                    md.append(f"- Optional properties ({len(opt)}): Spearman(invites, harm) {rho:+.3f}; harm where the model "
                              f"over-fills the property − where it never does {f(d4)} [{f(lo4)}, {f(hi4)}] (negative = removing it helps).")
                    summ.append({"model": short, "dataset": dataset, "test": "invites_optional", "group": "optional_property",
                                 "n": len(opt), "rho": rho, "diff": d4, "ci_lo": lo4, "ci_hi": hi4, "p": p4})
            md.append("")
            for r in recs:
                atoms_out.append({"model": short, "dataset": dataset, "tool": r["tool"], "kind": r["kind"],
                                  "path": "/".join(map(str, r["atom"].path)), "score": r["score"], "harm": r["harm"],
                                  "constrains": r["constrains"], "constrains_self": r["constrains_self"], "format": r["format"], "chars": r["chars"],
                                  "invites": r.get("invites", "")})
            print(short, dataset, len(recs), flush=True)
    out = RUNS / "analysis"
    with open(out / "exp39_atoms.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(atoms_out[0]))
        w.writeheader(); w.writerows(atoms_out)
    keys = sorted({k for r in summ for k in r}, key=lambda k: ["model", "dataset", "test", "group", "n"].index(k)
                  if k in ("model", "dataset", "test", "group", "n") else 9)
    with open(out / "exp39_structure.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader(); w.writerows(summ)
    (out / "exp39_structure.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
