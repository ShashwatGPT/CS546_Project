"""E21 kind controls for the larger models, on BFCL (no model calls).

    vgc_kind_b           E12's kind-aware thresholds (examples/build_tier1.py), for models build_tier1 does not build
    vgc_keepstruct@<τ>   VGC that never deletes enum, enum value or default atoms (vgc.baselines.STRUCT_KINDS), nor an
                         atom that holds one (an optional property with a default or enum); every other atom as vgc@τ

From each model's stored scores, as examples/score_vgc.py and examples/build_tier1.py build vgc@τ and vgc_kind_b. Adds
the tables and their BFCL token counts to runs/vgc/<model>/compressed_tools_extra.json and token_counts_extra.json,
append only, as build_tier1 does (entries already there must come out unchanged). Needs `transformers`
(the .venv-baselines environment).

    .venv-baselines/bin/python examples/build_e21_kinds.py --models qwen2.5:14b-instruct-q8_0 qwen2.5:32b-instruct-q8_0

--keepstruct-only builds only vgc_keepstruct@τ (for models whose vgc_kind_b examples/build_tier1.py already built).
RoTBench has no enum or default atoms, so keepstruct is plain VGC there; BFCL only.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.build_tier1 import DESCRIPTION_KINDS, KIND_TAUS, PARAM_KINDS, changed_entries, write_json
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at
from vgc.baselines import STRUCT_KINDS, apply_table
from vgc.benchmarks import load_tasks, messages, tool_block
from vgc.core import coarsest, is_within

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
DATASET = "bfcl"
KEEPSTRUCT_TAUS = (0.8, 0.5)


def tables(scores, tools, atomizer):
    table = {}
    for fp, atom_scores in scores.items():
        schema = ToolSchema(tools[fp][0])
        kinds = lambda ks: [a for a in atom_scores if a.kind in ks]
        tau_d, tau_p = KIND_TAUS["vgc_kind_b"]
        chosen = coarsest(deletions_at(atom_scores, tau_d, kinds(DESCRIPTION_KINDS))
                          + deletions_at(atom_scores, tau_p, kinds(PARAM_KINDS)))
        table.setdefault("vgc_kind_b", {})[fp] = atomizer.delete(schema, chosen).to_dict()
        struct = [a for a in atom_scores if a.kind in STRUCT_KINDS]
        eligible = [a for a in atom_scores if a.kind not in STRUCT_KINDS
                    and not any(is_within(s.path, a.path) for s in struct)]  # nor what holds one (optional property)
        for tau in KEEPSTRUCT_TAUS:
            table.setdefault(f"vgc_keepstruct@{tau:g}", {})[fp] = atomizer.delete(
                schema, deletions_at(atom_scores, tau, eligible)).to_dict()
    return table


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--keepstruct-only", action="store_true", help="skip vgc_kind_b")
    args = parser.parse_args(argv)
    atomizer, tools, tasks = ToolSchemaAtomizer(), unique_tools([DATASET]), load_tasks(DATASET, ROOT / "data")
    for model in args.models:
        folder = RUNS / "vgc" / slug(model)
        scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                  for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in tools}
        if set(tools) - set(scores):
            raise SystemExit(f"{model}: {len(set(tools) - set(scores))} BFCL tools are not scored")
        table = tables(scores, tools, atomizer)
        if args.keepstruct_only:
            table = {c: v for c, v in table.items() if c.startswith("vgc_keepstruct")}
        tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(model)])
        counts = {DATASET: {}}
        for condition in table:
            rows = {}
            for task in tasks:
                compressed = [apply_table(tool, condition, table) for tool in task.tools]
                system, user = messages(task, compressed)
                rows[task.id] = [len(tokenizer.encode(tool_block(task, compressed))),
                                 len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                 + sum(len(tokenizer.encode(c)) for _, c in task.history)]
            counts[DATASET][condition] = rows

        tables_path, counts_path = folder / "compressed_tools_extra.json", folder / "token_counts_extra.json"
        if tables_path.exists():  # append only, as examples/build_tier1.py
            old = json.loads(tables_path.read_text(encoding="utf-8"))
            changed = changed_entries(old, table)
            if changed:
                raise SystemExit(f"{model}: {len(changed)} existing entries would change, e.g. {changed[:3]}")
            for c in old:
                table.setdefault(c, {}).update({fp: v for fp, v in old[c].items() if fp not in table[c]})
        if counts_path.exists():
            for d, by_condition in json.loads(counts_path.read_text()).items():
                for c, rows in by_condition.items():
                    if d in counts and c in counts[d] and counts[d][c] != rows:
                        raise SystemExit(f"{model}: token counts of {d}/{c} would change")
                    counts.setdefault(d, {}).setdefault(c, rows)
        write_json(tables_path, table, ensure_ascii=False)
        write_json(counts_path, counts)
        none = {t.id: n for t in tasks for n in [len(tokenizer.encode(tool_block(t, t.tools)))]}
        for condition in sorted(c for c in counts[DATASET] if c.startswith(("vgc_kind_b", "vgc_keepstruct"))):
            saved = 1 - sum(r[0] for r in counts[DATASET][condition].values()) / sum(none.values())
            print(f"{model} {DATASET}/{condition}: schema saved {saved:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
