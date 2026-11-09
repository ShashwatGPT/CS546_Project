"""Tier-1 control schemas from the stored VGC scores (no model calls): E18, E20 and E12 of TODOs.md, section 3b.

Needs `transformers` (the .venv-baselines environment), for token counts with each target model's tokenizer.

    random@<τ>_s<k>   E18: delete random atoms (seed k) until the schema saving matches vgc@<τ>'s
    inverse@<τ>       E18: delete the lowest-scored atoms first, up to the same saving
    xfer_vgc@<τ>      E20: the other model's vgc@<τ> schemas (cross-model transfer)
    xfer_vgc_text@<τ> E20: the other model's vgc_text@<τ> schemas
    vgc_kind_a        E12: (param_)description(_sentence) atoms at τ = 0.5 / 0.9, enums, defaults, optional properties never
    vgc_kind_b        E12: the same with descriptions at τ = 0.8
    hist_vgc@<τ>      E14 (token counts only, RoTBench): tools called in the history stay uncompressed
    hist_vgc_text@<τ> E14: the same over vgc_text@<τ>
    opaque_none, opaque_vgc@<τ>   E16 (token counts only; BFCL, MetaTool): tool names replaced by tool_<k>
    opaque_scrub_none, opaque_scrub_vgc@<τ>   E16: also inside the tool's own descriptions (counts of the
                      replacements per dataset in runs/vgc/e16_scrub.json)
    bm25top<k>, bm25top<k>_vgc_text@0.8   E22 (token counts only; MetaTool): the k tools BM25 ranks highest
    dense<k>, dense<k>_vgc_text@0.8, dense10_vgc@0.5   E22: the k tools bge-small-en-v1.5 ranks highest
    vgc_j70b@<τ>      E15b: VGC with the Llama-3.3-70B judge's scores (scores_j70b.jsonl), also vgc_text_j70b@<τ>
    vgc_k3@<τ>        E11: VGC with the mean of 3 judgements at temperature 0.7 (scores_k3.jsonl)
    easytool          E24: descriptions rewritten by the target model (easytool.jsonl, examples/rewrite_easytool.py)
    vgc_contrast@<τ>  E13 (MetaTool): VGC deleting only atoms that also pass the contrastive test (contrast.jsonl,
                      examples/score_contrast.py)

Built when the score file covers every tool of a dataset. With the 70B scores, the per-atom agreement with the 4B judge
(Spearman's ρ, and Cohen's κ of pass/fail at τ = 0.8) goes to runs/vgc/judge_agreement.json.

Random and inverse deletion use the same atoms vgc@τ may delete (every scored atom), the same atomizer and the same
parent/child rules (`coarsest`, then `spare_weakest_child`, with the deletion order standing in for the score), so the
call contract is protected exactly as in VGC. Saving is matched per dataset as `schema_saved` measures it (schema tokens
of every task against `none`): first each tool's own saving is matched to its vgc@τ saving, then single atoms are added
to or taken back from tools in a seeded order until the dataset's saving is within 0.1 pp of the target. The exact
savings are checked afterwards and the run fails if any is off by more than 0.5 pp; targets and achieved savings are
written to tier1_matching.json.

Writes runs/vgc/<model>/compressed_tools_extra.json and token_counts_extra.json, which examples/run_baselines.py reads
next to compressed_tools.json (examples/score_vgc.py --phase compress rewrites that file, so these tables live apart).
Entries already in the extra files must come out unchanged (a rerun with more datasets only adds).

    .venv-baselines/bin/python examples/build_tier1.py --datasets metatool bfcl rotbench
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.run_baselines import scrub_name, slug, task_view, tokenizer_label
from examples.score_vgc import atom_from, read_lines, unique_tools
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at, shards
from vgc.baselines import apply_table
from vgc.benchmarks import DATASETS, load_tasks, messages, tool_block
from vgc.baselines import VGC_TEXT_KINDS, map_descriptions
from vgc.core import coarsest, spare_weakest_child

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
MODELS = ("qwen2.5:7b-instruct-q8_0", "llama3.1:8b-instruct-q8_0")
TAUS = (0.95, 0.8, 0.5)
SEEDS = (0, 1, 2)
DESCRIPTION_KINDS = ("description", "description_sentence")
PARAM_KINDS = ("param_description", "param_description_sentence")
KIND_TAUS = {"vgc_kind_a": (0.5, 0.9), "vgc_kind_b": (0.8, 0.9)}  # (descriptions, parameter descriptions)
TOLERANCE = 0.005  # ±0.5 pp
OPAQUE = [f"opaque_{s}{c}" for s in ("", "scrub_") for c in ["none"] + [f"vgc@{t:g}" for t in TAUS]]  # E16
RETRIEVAL = ([f"{r}{k}{s}" for r in ("bm25top", "dense") for k in (5, 10) for s in ("", "_vgc_text@0.8")]
             + ["dense10_vgc@0.5"])  # E22, on metatool


def inner_condition(condition):
    """The schema table a per-task condition draws on: hist_vgc@0.8 -> vgc@0.8, opaque_none -> none, bm25top5 -> none."""
    if condition.startswith("hist_"):
        return condition[len("hist_"):]
    if condition.startswith("opaque_scrub_"):
        return condition[len("opaque_scrub_"):]
    if condition.startswith("opaque_"):
        return condition[len("opaque_"):]
    if condition.startswith(("bm25top", "dense")):
        return condition.partition("_")[2] or "none"
    return condition
ALT_SCORES = {"j70b": ("scores_j70b.jsonl", ("vgc", "vgc_text"), TAUS),   # E15b
              "k3": ("scores_k3.jsonl", ("vgc",), HYPERPARAMETERS.vgc_eval_taus)}  # E11


def ranks(values):
    """Average ranks (1-based), ties sharing their mean rank."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out, i = [0.0] * len(values), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    var = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return cov / var if var else float("nan")


def kappa(x, y):
    """Cohen's κ of two binary labelings."""
    n = len(x)
    observed = sum(a == b for a, b in zip(x, y)) / n
    px, py = sum(x) / n, sum(y) / n
    expected = px * py + (1 - px) * (1 - py)
    return (observed - expected) / (1 - expected) if expected < 1 else float("nan")


def write_json(path, data, **kwargs):
    """Replace a file atomically: run units read these tables while a build may run."""
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, **kwargs) + "\n", encoding="utf-8")
    temporary.replace(path)


def ordered_deletion(atoms, order, k):
    """The deletion set for the first `k` atoms of `order`, under VGC's parent/child rules (rank stands in for score)."""
    rank = {a: i for i, a in enumerate(order)}
    chosen = order[:k]
    # spare_weakest_child spares the lowest-scored child; the child deleted last is the one to spare here.
    return spare_weakest_child(coarsest(chosen), atoms, {a: -rank[a] for a in atoms})


class Tokens:
    """Schema tokens of one tool as it appears in one dataset's tool block (for matching; exact counts come later)."""

    def __init__(self, tokenizer):
        self.tokenizer, self.cache = tokenizer, {}

    def __call__(self, dataset, tool):
        key = (dataset, json.dumps(tool, sort_keys=True))
        if key not in self.cache:
            text = json.dumps(tool, ensure_ascii=False) if dataset == "metatool" else (
                json.dumps([tool], ensure_ascii=False, indent=2) if dataset == "bfcl" else json.dumps([tool]))
            self.cache[key] = len(self.tokenizer.encode(text))
        return self.cache[key]


def match_dataset(dataset, home_tools, uses, steps, target_tokens, tokens, rng):
    """Choose a step count per tool so the dataset's schema tokens approach `target_tokens`.

    `steps[fp]` is a list of compressed schemas, one per number of deleted atoms (0 = original). Each tool starts at the
    count whose saving is closest to its own target (set by the caller in `start`), then single steps are added or
    taken back, tools in a seeded order, until the total is within 0.1 pp of the target or nothing moves it closer.
    """
    count = {fp: steps[fp]["start"] for fp in home_tools}
    size = lambda fp, k: tokens(dataset, steps[fp]["schemas"][k]) * uses[fp]
    total = sum(size(fp, count[fp]) for fp in home_tools) + steps["_fixed"]
    original = steps["_original"]
    order = sorted(home_tools)
    rng.shuffle(order)
    for _ in range(50):
        gap = total - target_tokens
        if abs(gap) <= 0.001 * original:
            break
        moved = False
        for fp in order:
            k, last = count[fp], len(steps[fp]["schemas"]) - 1
            nk = k + 1 if gap > 0 else k - 1
            if not 0 <= nk <= last:
                continue
            delta = size(fp, nk) - size(fp, k)
            if abs(gap + delta) < abs(gap):
                count[fp], total, gap, moved = nk, total + delta, gap + delta, True
                if abs(gap) <= 0.001 * original:
                    break
        if not moved:
            break
    return count


def changed_entries(old: dict, table: dict) -> list:
    """(condition, fingerprint) of entries in `old` that `table` builds again with a different value. Tools this run
    does not build (e.g. rotbench_noisy's when only the clean datasets are built) are not compared: they are kept."""
    return [(c, fp) for c in old for fp in old[c] if fp in table.get(c, {}) and table[c][fp] != old[c][fp]]

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--datasets", nargs="+", default=["metatool", "bfcl", "rotbench"], choices=DATASETS)
    parser.add_argument("--models", nargs="+", default=list(MODELS))
    args = parser.parse_args(argv)
    atomizer = ToolSchemaAtomizer()
    tools = unique_tools(args.datasets)
    tasks = {d: load_tasks(d, ROOT / "data") for d in args.datasets}
    home = {}  # each tool is matched in the first dataset that uses it
    for d in args.datasets:
        for t in tasks[d]:
            for tool in t.tools:
                home.setdefault(ToolSchema(tool).fingerprint(), d)
    base_counts = json.loads((ROOT / "data/baselines/token_counts.json").read_text())
    # the 7B/8B pair (E20 transfers between them) and any further model asked for (E21 models: E18 controls, E12, E24)
    vgc = {m: json.loads((RUNS / "vgc" / slug(m) / "compressed_tools.json").read_text(encoding="utf-8"))
           for m in dict.fromkeys(list(MODELS) + args.models)}
    with (RUNS / "vgc/.build_tier1.lock.tmp").open("a") as lock:  # one build at a time (several units may build)
        fcntl.flock(lock, fcntl.LOCK_EX)
        return build(args, atomizer, tools, tasks, home, base_counts, vgc)


def build(args, atomizer, tools, tasks, home, base_counts, vgc):
    for model in args.models:
        folder = RUNS / "vgc" / slug(model)
        label = tokenizer_label(model)
        tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[label])
        tokens = Tokens(tokenizer)
        vgc_counts = json.loads((folder / "token_counts.json").read_text())
        scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                  for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in tools}
        missing = set(tools) - set(scores)
        if missing:
            raise SystemExit(f"{model}: {len(missing)} tools of {args.datasets} are not scored")
        table, matching = {}, {}

        # E12, kind-aware thresholds
        for name, (tau_d, tau_p) in KIND_TAUS.items():
            for fp, table_scores in scores.items():
                schema = ToolSchema(tools[fp][0])
                kinds = lambda ks: [a for a in table_scores if a.kind in ks]
                chosen = coarsest(deletions_at(table_scores, tau_d, kinds(DESCRIPTION_KINDS))
                                  + deletions_at(table_scores, tau_p, kinds(PARAM_KINDS)))
                table.setdefault(name, {})[fp] = atomizer.delete(schema, chosen).to_dict()

        # E15b and E11, VGC from other score files
        agreement = {}
        for tag, (name, methods, taus) in ALT_SCORES.items():
            alt = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                   for r in read_lines(folder / name) if r["fingerprint"] in tools}
            for fp, alt_scores in alt.items():
                schema = ToolSchema(tools[fp][0])
                for method in methods:
                    eligible = [a for a in alt_scores if a.kind in VGC_TEXT_KINDS] if method == "vgc_text" else None
                    for tau in taus:
                        chosen = deletions_at(alt_scores, tau, eligible)
                        table.setdefault(f"{method}_{tag}@{tau:g}", {})[fp] = atomizer.delete(schema, chosen).to_dict()
            if tag == "j70b" and alt:
                pairs = [(scores[fp][a], alt[fp][a]) for fp in alt for a in alt[fp] if a in scores[fp]]
                small, large = [p[0] for p in pairs], [p[1] for p in pairs]
                agreement = {"atoms": len(pairs), "tools": len(alt), "spearman": round(spearman(small, large), 4),
                             "kappa@0.8": round(kappa([v >= 0.8 for v in small], [v >= 0.8 for v in large]), 4),
                             "pass@0.8": {"judge_4b": round(sum(v >= 0.8 for v in small) / len(pairs), 4),
                                          "judge_70b": round(sum(v >= 0.8 for v in large) / len(pairs), 4)}}

        # E13, the judge and the contrastive test must both pass
        contrast = {r["fingerprint"]: {atom_from(a["atom"]) for a in r["atoms"] if a["deletable"]}
                    for r in read_lines(folder / "contrast.jsonl") if r["fingerprint"] in scores}
        for fp, deletable in contrast.items():
            schema = ToolSchema(tools[fp][0])
            for tau in TAUS:
                chosen = deletions_at(scores[fp], tau, [a for a in scores[fp] if a in deletable])
                table.setdefault(f"vgc_contrast@{tau:g}", {})[fp] = atomizer.delete(schema, chosen).to_dict()

        # E24, the EASYTOOL-style rewrites
        rewrites = {r["fingerprint"]: dict(r["rewrites"]) for r in read_lines(folder / "easytool.jsonl")
                    if r["fingerprint"] in tools}
        for fp, texts in rewrites.items():
            table.setdefault("easytool", {})[fp] = map_descriptions(tools[fp][0], lambda t, m=texts: m.get(t, t))

        # E20, the other model's VGC schemas (between the 7B/8B pair only)
        others = [m for m in MODELS if m != model] if model in MODELS else []
        for tau in TAUS if others else ():
            for method in ("vgc", "vgc_text"):
                source = vgc[others[0]][f"{method}@{tau:g}"]
                table[f"xfer_{method}@{tau:g}"] = {fp: source[fp] for fp in scores if fp in source}

        # E18, random and inverse deletion at the saving of vgc@τ
        for tau in TAUS:
            condition = f"vgc@{tau:g}"
            orders = {f"inverse@{tau:g}": {fp: sorted(s, key=lambda a: s[a]) for fp, s in scores.items()}}
            for seed in SEEDS:
                per_tool = {}
                for fp, s in scores.items():
                    atoms = sorted(s, key=lambda a: (repr(a.path), a.kind))
                    random.Random(f"{seed}:{fp}").shuffle(atoms)
                    per_tool[fp] = atoms
                orders[f"random@{tau:g}_s{seed}"] = per_tool
            for name, order in orders.items():
                steps = {}
                for fp, s in scores.items():
                    schema, atoms = ToolSchema(tools[fp][0]), list(s)
                    seen, schemas = [], []
                    for k in range(len(order[fp]) + 1):
                        deleted = ordered_deletion(atoms, order[fp], k)
                        key = tuple(sorted((a.path, a.kind) for a in deleted))
                        if seen and key == seen[-1]:
                            continue  # an atom already covered by a deleted parent changes nothing
                        seen.append(key)
                        schemas.append(atomizer.delete(schema, deleted).to_dict())
                    d = home[fp]
                    want = tokens(d, vgc[model][condition][fp])
                    start = min(range(len(schemas)), key=lambda k: (abs(tokens(d, schemas[k]) - want), k))
                    steps[fp] = {"schemas": schemas, "start": start}
                chosen = {}
                for d in args.datasets:
                    uses = {}
                    for t in tasks[d]:
                        for tool in t.tools:
                            fp = ToolSchema(tool).fingerprint()
                            uses[fp] = uses.get(fp, 0) + 1
                    mine = [fp for fp in uses if home[fp] == d]
                    fixed = sum(tokens(d, steps[fp]["schemas"][chosen[fp]]) * n for fp, n in uses.items()
                                if fp not in mine)
                    original = sum(tokens(d, tools[fp][0]) * n for fp, n in uses.items())
                    target = sum(tokens(d, vgc[model][condition][fp]) * n for fp, n in uses.items())
                    steps["_fixed"], steps["_original"] = fixed, original
                    rng = random.Random(f"match:{name}:{d}")
                    chosen.update(match_dataset(d, mine, uses, steps, target, tokens, rng))
                table[name] = {fp: steps[fp]["schemas"][k] for fp, k in chosen.items()}

        # Token counts, exactly as examples/build_vgc.py counts them; E14's hist_* conditions on RoTBench only (their
        # schemas are per task, from the vgc@τ tables, so they have no table entries of their own).
        counts = {}
        hist = [f"hist_{m}@{t:g}" for m in ("vgc", "vgc_text") for t in TAUS]
        views = {"bfcl": OPAQUE, "metatool": OPAQUE + RETRIEVAL}  # E16, E22: per-task views
        lookup = {**vgc[model], **table}
        for d in args.datasets:
            counts[d] = {}
            for condition in list(table) + (hist if d.startswith("rotbench") else []) + views.get(d, []):
                if condition.startswith("xfer_vgc_text") and d == "metatool":
                    continue
                needed = inner_condition(condition)
                if needed in ("none", "") or needed not in lookup:
                    if needed not in ("none", ""):
                        continue
                elif any(ToolSchema(tool).fingerprint() not in lookup[needed] for t in tasks[d] for tool in t.tools):
                    continue
                rows = {}
                for task in tasks[d]:
                    view, compressed = task_view(task, condition, lookup)
                    system, user = messages(view, compressed)
                    rows[task.id] = [len(tokenizer.encode(tool_block(view, compressed))),
                                     len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                                     + sum(len(tokenizer.encode(c)) for _, c in task.history)]
                counts[d][condition] = rows
        for d in args.datasets:
            none = sum(r[0] for r in base_counts[label][d]["none"].values())
            saved = lambda c: 1 - sum(r[0] for r in (vgc_counts[d][c] if c in vgc_counts[d] else counts[d][c]).values()) / none
            for tau in TAUS:
                target = saved(f"vgc@{tau:g}")
                for name in [f"inverse@{tau:g}"] + [f"random@{tau:g}_s{s}" for s in SEEDS]:
                    got = saved(name)
                    matching.setdefault(d, {})[name] = {"target": round(target, 5), "achieved": round(got, 5),
                                                        "gap_pp": round(100 * (got - target), 3)}
                    if abs(got - target) > TOLERANCE:
                        raise SystemExit(f"{model} {d} {name}: saving {got:.4f}, vgc@{tau:g} {target:.4f}")

        # E16: how many name mentions the scrubbed variant replaces (model-independent: original schemas)
        scrub = {}
        for d in ("bfcl", "metatool"):
            if d in tasks:
                seen = {}
                for task in tasks[d]:
                    for tool in task.tools:
                        seen.setdefault(ToolSchema(tool).fingerprint(), scrub_name(tool, tool["name"], "tool_k")[1])
                scrub[d] = {"tools": len(seen), "tools_mentioning_their_name": sum(n > 0 for n in seen.values()),
                            "replacements": sum(seen.values())}
        if scrub:
            write_json(RUNS / "vgc/e16_scrub.json", scrub, indent=2)

        # Append only: entries written before must not change
        old = shards.load(folder, "compressed_tools_extra")
        changed = changed_entries(old, table)
        if changed:
            raise SystemExit(f"{model}: {len(changed)} existing entries would change, e.g. {changed[:3]}")
        for c in old:
            table.setdefault(c, {}).update({fp: v for fp, v in old[c].items() if fp not in table[c]})
        for d, by_condition in shards.load(folder, "token_counts_extra", depth=2).items():
            for c, rows in by_condition.items():
                if d in counts and c in counts[d] and counts[d][c] != rows:
                    raise SystemExit(f"{model}: token counts of {d}/{c} would change")
                counts.setdefault(d, {}).setdefault(c, rows)
        # over numbered shards (vgc/shards.py): new conditions go to the newest, or a new one past 80 MB
        shards.write(folder, "compressed_tools_extra", table, ensure_ascii=False)
        shards.write(folder, "token_counts_extra", counts, depth=2)
        old_matching = folder / "tier1_matching.json"
        merged = json.loads(old_matching.read_text()) if old_matching.exists() else {}
        merged.update(matching)
        write_json(old_matching, merged, indent=2)
        if agreement:
            path = RUNS / "vgc/judge_agreement.json"
            all_agreement = json.loads(path.read_text()) if path.exists() else {}
            all_agreement[model] = {"judges": ["qwen3.5:4b (scores.jsonl)", "llama3.3:70b-instruct-q4_K_M "
                                               "(scores_j70b.jsonl)"], "datasets": args.datasets, **agreement}
            write_json(path, all_agreement, indent=2)
            print(f"{model}: judge agreement {agreement}")
        for d, by_name in matching.items():
            worst = max(abs(v["gap_pp"]) for v in by_name.values())
            print(f"{model} {d}: {len(counts[d])} conditions, largest saving gap {worst:.2f} pp")
    return 0


if __name__ == "__main__":
    sys.exit(main())
