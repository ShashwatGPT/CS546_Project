"""Exp 30 (RQ1, no model calls): which schema components VGC deletes, by kind, on every dataset.

examples/e21_deleted_by_kind.py (BFCL, 3 thresholds) extended to the 4 datasets x 5 target models x τ in
{0.95, 0.9, 0.8, 0.7, 0.5}. VGC's deletions are recomputed from the stored scores (`deletions_at`, every kind
eligible); each unique tool of a dataset counts once. The columns are E21's:

    share_of_deleted            deleted atoms of the kind / all deleted atoms (counts)
    share_of_deleted_tokens     tokens of the deleted atoms of the kind / tokens of all deleted atoms
    kind_tokens_removed_share   share of the kind's tokens removed, directly or with a deleted parent

An atom's token cost is the rendered schema's tokens minus its tokens with that atom alone deleted (the model's
tokenizer), so an atom and its parent overlap; within one kind they do not. The .md has the top kind per
(dataset, τ) with shares averaged over the 5 models, and the mean share of every kind.

    .venv-baselines/bin/python examples/exp30_kind_by_tau.py  ->  runs/analysis/exp30_kind_by_tau.csv, .md
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.e18_paired import write
from examples.e21_deleted_by_kind import MODELS, RUNS
from examples.run_baselines import slug, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at, stats
from vgc.benchmarks import DATASETS
from vgc.core import is_within

TAUS = (0.95, 0.9, 0.8, 0.7, 0.5)
FIELDS = ["model", "dataset", "tau", "kind", "tools", "atoms", "deleted", "share_of_deleted", "deleted_tokens",
          "share_of_deleted_tokens", "kind_tokens", "kind_tokens_removed_share"]


def analyse(model, tools, atomizer, tokenizers, costs):
    """Rows for one model; `costs` caches atom token costs per tokenizer (the Qwen models share one)."""
    label = tokenizer_label(model)
    scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
              for r in read_lines(RUNS / "vgc" / slug(model) / "scores.jsonl") if r["fingerprint"] in tools}
    if label not in tokenizers:
        tokenizers[label] = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
    size = lambda schema: len(tokenizers[label].encode(schema.render()))
    cost = costs.setdefault(label, {})
    for fp, table in scores.items():
        schema, full = ToolSchema(tools[fp][0]), None
        for atom in table:
            if (fp, atom) not in cost:
                full = size(schema) if full is None else full
                cost[fp, atom] = full - size(atomizer.delete(schema, [atom]))
    deleted = {tau: {fp: deletions_at(table, tau) for fp, table in scores.items()} for tau in TAUS}
    rows, skipped = [], []
    for dataset in DATASETS:
        mine = [fp for fp, (_, where) in tools.items() if dataset in where]
        if any(fp not in scores for fp in mine):
            skipped.append(dataset)
            continue
        kinds = defaultdict(list)
        for fp in mine:
            for atom in scores[fp]:
                kinds[atom.kind].append((fp, atom))
        for tau in TAUS:
            chosen = [(fp, a) for fp in mine for a in deleted[tau][fp]]
            total_tokens = sum(cost[k] for k in chosen) or 1
            for kind in sorted(kinds):
                gone = [k for k in chosen if k[1].kind == kind]
                removed = [(fp, a) for fp, a in kinds[kind]
                           if any(a == d or is_within(a.path, d.path) for d in deleted[tau][fp])]
                kind_tokens = sum(cost[k] for k in kinds[kind])
                rows.append({"model": slug(model), "dataset": dataset, "tau": tau, "kind": kind, "tools": len(mine),
                             "atoms": len(kinds[kind]), "deleted": len(gone),
                             "share_of_deleted": len(gone) / (len(chosen) or 1),
                             "deleted_tokens": sum(cost[k] for k in gone),
                             "share_of_deleted_tokens": sum(cost[k] for k in gone) / total_tokens,
                             "kind_tokens": kind_tokens,
                             "kind_tokens_removed_share": sum(cost[k] for k in removed) / (kind_tokens or 1)})
    return rows, skipped


def summaries(rows):
    """(top kind per dataset and τ, mean share per dataset, τ and kind): shares averaged over the models."""
    cells = defaultdict(lambda: defaultdict(list))
    for r in rows:
        cells[r["dataset"], r["tau"]][r["kind"]].append(r)
    top, table = [], []
    for (dataset, tau), by_kind in cells.items():
        mean = {k: {f: sum(r[f] for r in rs) / len(rs) for f in ("share_of_deleted", "share_of_deleted_tokens",
                                                                 "kind_tokens_removed_share")}
                for k, rs in by_kind.items()}
        rank = lambda field: sorted(mean, key=lambda k: -mean[k][field])
        by_tokens, by_count, by_removed = (rank(f) for f in ("share_of_deleted_tokens", "share_of_deleted",
                                                             "kind_tokens_removed_share"))
        first = by_tokens[0]
        wins = sum(1 for m in {r["model"] for rs in by_kind.values() for r in rs}
                   if max((r for rs in by_kind.values() for r in rs if r["model"] == m),
                          key=lambda r: r["share_of_deleted_tokens"])["kind"] == first)
        top.append({"dataset": dataset, "tau": tau, "models": len(next(iter(by_kind.values()))),
                    "top_kind_by_tokens": first, "share_of_deleted_tokens": mean[first]["share_of_deleted_tokens"],
                    "models_where_top": wins,
                    "second_kind": by_tokens[1] if len(by_tokens) > 1 else "",
                    "second_share": mean[by_tokens[1]]["share_of_deleted_tokens"] if len(by_tokens) > 1 else 0.0,
                    "top_kind_by_count": by_count[0], "share_of_deleted": mean[by_count[0]]["share_of_deleted"],
                    "most_removed_kind": by_removed[0],
                    "kind_tokens_removed_share": mean[by_removed[0]]["kind_tokens_removed_share"]})
        table += [{"dataset": dataset, "tau": tau, "kind": k, **mean[k]} for k in by_tokens]
    return top, table


def main(argv=None):
    tools, atomizer = unique_tools(DATASETS), ToolSchemaAtomizer()
    rows, tokenizers, costs = [], {}, {}
    for model in MODELS:
        found, skipped = analyse(model, tools, atomizer, tokenizers, costs)
        rows += found
        print(f"{model}: {len(found)} rows" + (f"; not fully scored: {', '.join(skipped)}" if skipped else ""), flush=True)
    out = RUNS / "analysis"
    write(rows, FIELDS, out / "exp30_kind_by_tau.csv")
    top, table = summaries(rows)
    text = ["# Exp 30 (RQ1): what VGC deletes, by kind", "",
            "4 datasets x 5 target models x τ in {0.95, 0.9, 0.8, 0.7, 0.5}; each unique tool counts once. Recomputed "
            "from the stored scores, no model calls. Per-model rows: exp30_kind_by_tau.csv.", "",
            "## Top kind per dataset and τ (shares averaged over the 5 models)", "",
            "`share_of_deleted_tokens`: the kind's part of all deleted tokens. `models_where_top`: models in which the "
            "same kind is first by tokens. `top_kind_by_count` uses atom counts. `most_removed_kind` is the kind that "
            "loses the largest share of its own tokens (`kind_tokens_removed_share`).", "",
            stats.to_markdown(top), "", "## Every kind (mean over the 5 models)", "", stats.to_markdown(table), ""]
    (out / "exp30_kind_by_tau.md").write_text("\n".join(text), encoding="utf-8")
    print(f"Wrote {out / 'exp30_kind_by_tau.csv'} and .md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
