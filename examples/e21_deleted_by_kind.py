"""E21: which atoms VGC deletes on BFCL, by kind, for each target model (no model calls).

For every model with BFCL scores (Qwen 7B/14B/32B, Llama 8B/70B) and τ in {0.95, 0.8, 0.5}, VGC's deletions are
recomputed from the stored scores exactly as examples/score_vgc.py --phase compress does (`deletions_at`, every kind
eligible). Each unique BFCL tool counts once (not once per task). Per kind:

    atoms               atoms of the kind
    deleted             atoms of the kind among the deleted (coarsest) atoms
    share_of_deleted    deleted / all deleted atoms
    deleted_tokens      tokens of the deleted atoms of the kind (each atom's cost: the rendered schema's tokens minus
                        its tokens with that atom alone deleted, with the model's tokenizer)
    share_of_deleted_tokens   deleted_tokens / all deleted atoms' tokens
    kind_tokens         the same cost summed over every atom of the kind
    kind_tokens_removed_share  share of kind_tokens removed, directly or with a deleted parent (an enum value goes with
                        its enum, a sentence with its description)

Atom costs are standalone, so an atom and its parent overlap; within one kind they do not (sentences are their own
kinds). Writes runs/vgc/e21_deleted_by_kind.csv and runs/vgc/e21_top_templates.csv: the 10 most frequently deleted atom
templates per model at τ = 0.8 ("default: <value>", "enum value: <value>", "optional property: <name>", or the text).
Needs `transformers` (the .venv-baselines environment).

    .venv-baselines/bin/python examples/e21_deleted_by_kind.py
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at
from vgc.core import is_within

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
MODELS = ("qwen2.5:7b-instruct-q8_0", "qwen2.5:14b-instruct-q8_0", "qwen2.5:32b-instruct-q8_0",
          "llama3.1:8b-instruct-q8_0", "llama3.3:70b-instruct-q4_K_M")
TAUS = (0.95, 0.8, 0.5)
TEMPLATE_TAU = 0.8
FIELDS = ["model", "tau", "kind", "atoms", "deleted", "share_of_deleted", "deleted_tokens", "share_of_deleted_tokens",
          "kind_tokens", "kind_tokens_removed_share"]


def value_at(tool, atom):
    """The atom's content in the tool dict: the value at its path, or the sentence its span cuts out."""
    path = atom.path[:-1] if atom.span else atom.path
    node = tool
    for key in path:
        try:
            node = node[key]
        except (KeyError, IndexError, TypeError):
            return None
    if atom.span and isinstance(node, str):
        return node[atom.span[0]:atom.span[1]]
    return node


def template(tool, atom):
    value = value_at(tool, atom)
    if atom.kind == "optional_property":
        return f"optional property: {atom.path[-1]}"
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    text = " ".join(str(text).split())
    label = {"default": "default", "enum": "enum", "enum_value": "enum value"}.get(atom.kind, atom.kind)
    return f"{label}: {text[:80]}"


def analyse(model, tools, atomizer):
    folder = RUNS / "vgc" / slug(model)
    scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
              for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in tools}
    if set(tools) - set(scores):
        return None, None
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(model)])
    size = lambda schema: len(tokenizer.encode(schema.render()))
    cost, kinds = {}, defaultdict(list)  # (fingerprint, atom) -> tokens; kind -> [(fingerprint, atom)]
    for fp, table in scores.items():
        schema = ToolSchema(tools[fp][0])
        full = size(schema)
        for atom in table:
            cost[fp, atom] = full - size(atomizer.delete(schema, [atom]))
            kinds[atom.kind].append((fp, atom))
    rows, templates = [], Counter()
    for tau in TAUS:
        deleted = {fp: deletions_at(table, tau) for fp, table in scores.items()}
        chosen = [(fp, a) for fp, atoms in deleted.items() for a in atoms]
        total_atoms, total_tokens = len(chosen), sum(cost[k] for k in chosen) or 1
        for kind in sorted(kinds):
            mine = [(fp, a) for fp, a in chosen if a.kind == kind]
            removed = [(fp, a) for fp, a in kinds[kind]
                       if any(a == d or is_within(a.path, d.path) for d in deleted[fp])]
            kind_tokens = sum(cost[k] for k in kinds[kind])
            rows.append({"model": model, "tau": tau, "kind": kind, "atoms": len(kinds[kind]), "deleted": len(mine),
                         "share_of_deleted": len(mine) / (total_atoms or 1),
                         "deleted_tokens": sum(cost[k] for k in mine),
                         "share_of_deleted_tokens": sum(cost[k] for k in mine) / total_tokens,
                         "kind_tokens": kind_tokens,
                         "kind_tokens_removed_share": sum(cost[k] for k in removed) / (kind_tokens or 1)})
        if tau == TEMPLATE_TAU:
            templates = Counter(template(tools[fp][0], a) for fp, a in chosen)
    return rows, templates


def write(rows, fields, path):
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()})
    tmp.replace(path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="+", default=list(MODELS))
    args = parser.parse_args(argv)
    tools, atomizer = unique_tools(["bfcl"]), ToolSchemaAtomizer()
    rows, top = [], []
    for model in args.models:
        found, templates = analyse(model, tools, atomizer)
        if found is None:
            print(f"skipped {model}: BFCL is not fully scored")
            continue
        rows += found
        top += [{"model": model, "tau": TEMPLATE_TAU, "rank": i + 1, "template": t, "count": n}
                for i, (t, n) in enumerate(templates.most_common(10))]
        print(f"{model}: {len(tools)} BFCL tools")
    write(rows, FIELDS, RUNS / "vgc/e21_deleted_by_kind.csv")
    write(top, ["model", "tau", "rank", "template", "count"], RUNS / "vgc/e21_top_templates.csv")
    print(f"Wrote {RUNS / 'vgc/e21_deleted_by_kind.csv'} and e21_top_templates.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
