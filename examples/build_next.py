"""Compressed tables for the next experiments (AnalysisVGC Section 10c; HANDOFF 3c). No model calls: every table comes
from stored scores, stored rows and the schemas themselves; only evaluating the tables needs a GPU.

    --exp 43   vgc_kind_b_protect (MetaTool): kind-aware VGC, except that no description atom that distinguishes the tool
               from its 5 nearest neighbours is deleted (distinctiveness >= 0.5, as in examples/exp43_step0.py)
    --exp 43r  nbr_rewrite (MetaTool): each description replaced by the target model's neighbour-conditioned rewrite
               (runs/vgc/<model>/nbr_rewrite.jsonl, from examples/rewrite_nbr.py, the only GPU step)
    --exp 44   vgc_crit (BFCL): delete every atom that pins nothing the model's own uncompressed calls use
               (Exp 39's label-free criterion, examples/exp39_structure.py), enums/defaults/optional properties included
    --exp 45   within-family transfer, written into the smaller model's folder: xq14_vgc08 / xq14_kindb (Qwen 14B's
               scores on Qwen 7B), xq32_vgc08 / xq32_kindb (Qwen 32B's on Qwen 7B), xl70_vgc08 / xl70_kindb (Llama 70B's
               on Llama 8B). vgc08 = vgc@0.8 deletions, kindb = vgc_kind_b deletions, from the larger model's scores
    --exp 49   adapt_t095 ... adapt_t05 (BFCL, RoTBench, noisy RoTBench): VGC-Adapt as a curve. Description threshold
               min(0.8, t), parameter-description threshold t; optional properties removed entirely when the Exp 36
               probe chose to remove them for that model and dataset (runs/analysis/exp36_probe.csv)

Tables go to runs/vgc/<model>/compressed_tools_extra*.json and token_counts_extra*.json (vgc/shards.py), the format
examples/run_baselines.py reads; entries already there must come out unchanged. The new condition names are
registered in vgc/baselines.py (NEXT_KINDS). Token counts use the model's tokenizer (transformers, .venv-baselines;
falls back to the `tokenizers` package with the local HF cache). --dry-run prints savings and writes nothing.

    .venv-baselines/bin/python examples/build_next.py --exp 44 --model qwen2.5:7b-instruct-q8_0 [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import fcntl
import glob
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_rule_only import without
from examples.build_tier1 import DESCRIPTION_KINDS, KIND_TAUS, PARAM_KINDS, changed_entries
from examples.exp39_structure import features, self_values
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at, shards
from vgc.benchmarks import load_tasks, messages, tool_block
from vgc.core import coarsest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
STRUCT = ("enum", "enum_value", "default", "optional_property")
EXP_DATASETS = {"43": ("metatool",), "43r": ("metatool",), "44": ("bfcl",), "45": ("bfcl",), "49": ("bfcl", "rotbench", "rotbench_noisy")}
TRANSFER = {"qwen2.5:7b-instruct-q8_0": (("xq14", "qwen2.5:14b-instruct-q8_0"), ("xq32", "qwen2.5:32b-instruct-q8_0")),
            "llama3.1:8b-instruct-q8_0": (("xl70", "llama3.3:70b-instruct-q4_K_M"),)}
SWEEP = (0.95, 0.9, 0.8, 0.7, 0.5)


def tokenizer_for(model):
    name = dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(model)]
    try:
        from examples.build_baselines import HFTokenizer
        return HFTokenizer(name)
    except Exception:  # no working transformers: the same tokenizer.json through the `tokenizers` package
        from tokenizers import Tokenizer
        path = sorted(glob.glob(str(Path.home() / f".cache/huggingface/hub/models--{name.replace('/', '--')}/snapshots/*/tokenizer.json")))[-1]
        tok = Tokenizer.from_file(path)

        class T:
            def encode(self, s):
                return tok.encode(s, add_special_tokens=False).ids
        return T()


def load_scores(model, fps):
    p = RUNS / "vgc" / slug(model) / "scores.jsonl"
    return {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]} for r in read_lines(p) if r["fingerprint"] in fps}


def kind_b(scores, taus=None):
    tau_d, tau_p = taus or KIND_TAUS["vgc_kind_b"]
    atoms = list(scores)
    kinds = lambda ks: [a for a in atoms if a.kind in ks]
    return coarsest(deletions_at(scores, tau_d, kinds(DESCRIPTION_KINDS)) + deletions_at(scores, tau_p, kinds(PARAM_KINDS)))


def table_43(model, tools, tasks, atomizer):
    from examples import exp43_step0 as e43   # distinctiveness against the 5 nearest neighbours (TF-IDF)
    from vgc.judges import atom_value
    scores = load_scores(model, tools)
    out = {"vgc_kind_b_protect": {}}
    for fp, s in scores.items():
        tool = tools[fp][0]
        sch = ToolSchema(tool)
        keep = [a for a in kind_b(s) if not (isinstance(atom_value(sch, a), str) and e43.distinct(atom_value(sch, a), tool["name"]) >= e43.SHARED)]
        out["vgc_kind_b_protect"][fp] = atomizer.delete(sch, keep).to_dict()
    return out


def table_44(model, tools, tasks, atomizer):
    scores = load_scores(model, tools)
    none = {}
    p = RUNS / "baselines" / slug(model) / "bfcl" / "none.jsonl"
    for r in map(json.loads, open(p, encoding="utf-8")):
        none[r["id"]] = r
    sv = defaultdict(lambda: defaultdict(set))   # fingerprint -> param -> values the model used
    for t in tasks["bfcl"]:
        if t.id not in none:
            continue
        for tool in t.tools:
            for k, v in self_values(none[t.id].get("reply"), "bfcl", tool["name"]).items():
                sv[ToolSchema(tool).fingerprint()][k] |= v
    out = {"vgc_crit": {}}
    for fp, s in scores.items():
        tool = tools[fp][0]
        chosen = [a for a in s if features(tool, a, sv[fp])[0] == 0]
        out["vgc_crit"][fp] = atomizer.delete(ToolSchema(tool), coarsest(chosen)).to_dict()
    return out


def table_45(model, tools, tasks, atomizer):
    out = {}
    for prefix, donor in TRANSFER.get(model, ()):
        s_d = load_scores(donor, tools)
        out[f"{prefix}_vgc08"], out[f"{prefix}_kindb"] = {}, {}
        for fp, s in s_d.items():
            sch = ToolSchema(tools[fp][0])
            out[f"{prefix}_vgc08"][fp] = atomizer.delete(sch, deletions_at(s, 0.8)).to_dict()
            out[f"{prefix}_kindb"][fp] = atomizer.delete(sch, kind_b(s)).to_dict()
    return out


def table_49(model, tools, tasks, atomizer):
    remove = {}
    for r in csv.DictReader(open(ROOT / "runs/analysis/exp36_probe.csv")):
        if r["model"] == slug(model):
            remove[r["dataset"]] = float(r["remove_chosen"] or 0) > 0.5
    scores = load_scores(model, tools)
    out = {}
    for t in SWEEP:
        name = f"adapt_t{str(t).replace('0.', '0')}"   # adapt_t095, adapt_t09, adapt_t08, adapt_t07, adapt_t05
        out[name] = {}
        for fp, s in scores.items():
            tool, ds = tools[fp]
            sch = ToolSchema(tool)
            data = atomizer.delete(sch, kind_b(s, (min(0.8, t), t))).to_dict()
            if any(remove.get(d) for d in ds):
                data = without(data, [a.path for a in s if a.kind == "optional_property"])
            out[name][fp] = data
    return out


def table_43r(model, tools, tasks, atomizer):
    rows = {r["fingerprint"]: r for r in read_lines(RUNS / "vgc" / slug(model) / "nbr_rewrite.jsonl")}
    if not rows:
        raise SystemExit("no nbr_rewrite.jsonl yet: run examples/rewrite_nbr.py --model <m> first (GPU)")
    out = {"nbr_rewrite": {}}
    for fp, (tool, _) in tools.items():
        if fp in rows:
            out["nbr_rewrite"][fp] = {**tool, "description": rows[fp]["rewrite"]}
    return out


BUILDERS = {"43": table_43, "43r": table_43r, "44": table_44, "45": table_45, "49": table_49}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--exp", required=True, choices=sorted(BUILDERS))
    ap.add_argument("--model", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    datasets = EXP_DATASETS[args.exp]
    atomizer = ToolSchemaAtomizer()
    raw = unique_tools(datasets)            # fingerprint -> (tool, datasets)
    tools = {fp: (v[0], v[1]) for fp, v in raw.items()}
    tasks = {d: load_tasks(d, DATA) for d in datasets}
    folder = RUNS / "vgc" / slug(args.model)
    table = BUILDERS[args.exp](args.model, tools, tasks, atomizer)
    if not table:
        raise SystemExit(f"nothing to build for --exp {args.exp} on {args.model}")
    tokenizer = tokenizer_for(args.model)
    base_counts = json.loads((DATA / "baselines/token_counts.json").read_text())[tokenizer_label(args.model)]
    counts = {}
    for d in datasets:
        counts[d] = {}
        none = sum(r[0] for r in base_counts[d]["none"].values())
        for c, by_fp in table.items():
            rows = {}
            for task in tasks[d]:
                comp = [by_fp.get(ToolSchema(t).fingerprint(), t) for t in task.tools]
                system, user = messages(task, comp)
                rows[task.id] = [len(tokenizer.encode(tool_block(task, comp))),
                                 len(tokenizer.encode(system)) + len(tokenizer.encode(user)) + sum(len(tokenizer.encode(x)) for _, x in task.history)]
            counts[d][c] = rows
            print(f"{args.model} {d} {c}: saves {100 * (1 - sum(r[0] for r in rows.values()) / none):.2f}% of schema tokens", flush=True)
            if args.exp == "43r":   # the same table after dense top-k retrieval (dense<k>_nbr_rewrite), MetaTool only
                import dataclasses
                rank = json.loads((RUNS / "text_baselines" / "dense_retrieval.json").read_text())["ranking"]
                for k in (5, 10):
                    rk = {}
                    for task in tasks[d]:
                        sub = [t for n in rank[task.id][:k] for t in task.tools if t["name"] == n]
                        view = dataclasses.replace(task, tools=tuple(sub))
                        comp = [by_fp.get(ToolSchema(t).fingerprint(), t) for t in sub]
                        system, user = messages(view, comp)
                        rk[task.id] = [len(tokenizer.encode(tool_block(view, comp))),
                                       len(tokenizer.encode(system)) + len(tokenizer.encode(user)) + sum(len(tokenizer.encode(x)) for _, x in view.history)]
                    counts[d][f"dense{k}_{c}"] = rk
                    print(f"{args.model} {d} dense{k}_{c}: saves {100 * (1 - sum(r[0] for r in rk.values()) / none):.2f}% of schema tokens", flush=True)
    if args.dry_run:
        return 0
    with (folder / ".build.lock.tmp").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = shards.load(folder, "compressed_tools_extra")
        changed = changed_entries(old, table)
        if changed:
            raise SystemExit(f"{len(changed)} existing entries would change, e.g. {changed[:3]}")
        merged = {c: dict(v) for c, v in old.items()}
        for c, v in table.items():
            merged.setdefault(c, {}).update(v)
        old_counts = shards.load(folder, "token_counts_extra", depth=2)
        for d, by_c in old_counts.items():
            for c, rows in by_c.items():
                counts.setdefault(d, {}).setdefault(c, rows)
        shards.write(folder, "compressed_tools_extra", merged, ensure_ascii=False)
        shards.write(folder, "token_counts_extra", counts, depth=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
