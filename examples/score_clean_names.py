"""Exp 15 (AnalysisVGC Section 10.3, 2026-11-15): clean-name rebuild for noisy RoTBench.

Noisy RoTBench changes tool and parameter names, not descriptions. Each noisy task has a Clean twin (same query, same
turn), each noisy tool a Clean tool with the same description, and most parameters a Clean parameter with the same
description and type (the rest are matched in order). This script shows the rebuilder the noisy tool with the Clean
tool and parameter names put back, then scores and deletes atoms on the noisy schema as usual: it tests whether the
noise in names, not in the atoms, misleads the verifier (H3).

    --phase regenerate   the target model rebuilds every atom of the clean-named view -> runs/vgc/<model>/regenerations_cn.jsonl
                         (atom paths translated back to the noisy names; tools whose names are already clean are not
                         rebuilt again: their stored rebuilds are reused at build time)
    --phase judge        the default judge scores them against the noisy schema         -> scores_cn.jsonl
    --phase build        vgc_cn@τ (τ = 0.8, 0.5): VGC on the noisy schemas with these scores; tables and
                         rotbench_noisy token counts appended to compressed_tools_extra / token_counts_extra
                         (needs transformers, .venv-baselines)

    python3 examples/score_clean_names.py --phase regenerate --model qwen2.5:7b-instruct-q8_0
"""
from __future__ import annotations

import argparse
import copy
from dataclasses import asdict
import json
import os
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples import score_vgc
from examples.score_vgc import atom_from, judge, read_lines, regenerate, repair_tail, slug
from vgc import HYPERPARAMETERS, ToolSchema, ToolSchemaAtomizer, deletions_at, shards
from vgc.benchmarks import load_tasks

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
TAUS = (0.8, 0.5)


def alignment():
    """{noisy fingerprint: (noisy tool, clean-named tool, {noisy key: clean key})} over rotbench_noisy's tools."""
    clean = {(t.query, t.id.startswith("rotbench_t3")): t for t in load_tasks("rotbench", ROOT / "data")}
    out = {}
    for task in load_tasks("rotbench_noisy", ROOT / "data"):
        twin = clean[(task.query, task.id.startswith("rotbench_t3"))]
        by_description = {}
        for tool in twin.tools:
            by_description.setdefault(tool.get("description"), tool)
        for tool in task.tools:
            fp = ToolSchema(tool).fingerprint()
            if fp in out:
                continue
            ref = by_description.get(tool.get("description"))
            if ref is None:
                out[fp] = (tool, copy.deepcopy(tool), {})
                continue
            props = (tool.get("parameters") or {}).get("properties") or {}
            ref_props = (ref.get("parameters") or {}).get("properties") or {}
            free = list(ref_props)
            keys = {}
            for key, value in props.items():  # same description and type first
                hit = next((k for k in free if (ref_props[k].get("description"), ref_props[k].get("type"))
                            == (value.get("description"), value.get("type"))), None)
                if hit is not None:
                    keys[key] = hit
                    free.remove(hit)
            rest = [k for k in props if k not in keys]
            for key, hit in zip(rest, free):  # then the rest in order
                keys[key] = hit
            if len(set(keys.values())) != len(keys):  # never two noisy keys onto one clean key
                keys = {}
            view = copy.deepcopy(tool)
            view["name"] = ref["name"]
            if props:
                view["parameters"]["properties"] = {keys.get(k, k): v for k, v in view["parameters"]["properties"].items()}
                if isinstance(view["parameters"].get("required"), list):
                    view["parameters"]["required"] = [keys.get(k, k) for k in view["parameters"]["required"]]
            out[fp] = (tool, view, keys)
    return out


def back(path, keys):
    """An atom path of the clean-named view in the noisy schema's names."""
    if path is None:
        return None
    path = list(path)
    if len(path) >= 3 and path[0] == "parameters" and path[1] == "properties":
        inverse = {v: k for k, v in keys.items()}
        path[2] = inverse.get(path[2], path[2])
    return path


def run(phase, args):
    folder = RUNS / "vgc" / slug(args.model)
    aligned = alignment()
    changed = {fp: v for fp, v in aligned.items() if v[1] != v[0]}
    atomizer = ToolSchemaAtomizer()
    if phase == "regenerate":
        target, done = folder / "regenerations_cn.jsonl", None
    else:
        target = folder / "scores_cn.jsonl"
    repair_tail(target)
    done = {r["fingerprint"] for r in read_lines(target)}
    source = {r["fingerprint"]: r for r in read_lines(folder / "regenerations_cn.jsonl")} if phase == "judge" else {}
    todo = [fp for fp in changed if fp not in done and (phase == "regenerate" or fp in source)]
    if args.limit:
        todo = todo[:args.limit]
    print(f"{phase}: {len(aligned)} noisy tools, {len(changed)} with names to put back, {len(done)} done, "
          f"{len(todo)} to go", flush=True)
    from concurrent.futures import ThreadPoolExecutor
    from threading import Lock
    lock, count, failed = Lock(), [0], []

    def work(fp):
        noisy, view, keys = changed[fp]
        try:
            if phase == "regenerate":
                body = regenerate(view, atomizer, args)
                for row in body["atoms"]:
                    row["atom"]["path"] = back(row["atom"]["path"], keys)
                    row["atom"]["parent"] = back(row["atom"]["parent"], keys)
                body["names"] = {"tool": view["name"], "parameters": keys}
            else:
                body = judge(noisy, source[fp], args)
        except Exception as exc:
            failed.append(noisy["name"])
            print(f"  failed {noisy['name']}: {exc!r}", flush=True)
            return
        row = {"fingerprint": fp, "name": noisy["name"], "model": args.model if phase == "regenerate"
               else args.judge_model, **body}
        with lock:
            with target.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            count[0] += 1
            if count[0] % 100 == 0 or count[0] == len(todo):
                print(f"  {count[0]}/{len(todo)} tools", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        list(executor.map(work, todo))
    print(f"{phase} done: {count[0]} tools, {len(failed)} failed", flush=True)
    return 1 if failed else 0


def build(args):
    from examples.build_baselines import HFTokenizer
    from examples.build_tier1 import changed_entries
    from examples.run_baselines import task_view, tokenizer_label
    from vgc.benchmarks import messages, tool_block
    folder = RUNS / "vgc" / slug(args.model)
    aligned = alignment()
    stored = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
              for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in aligned}
    clean_named = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                   for r in read_lines(folder / "scores_cn.jsonl")}
    changed = {fp for fp, v in aligned.items() if v[1] != v[0]}
    missing = changed - set(clean_named)
    if missing:
        raise SystemExit(f"{args.model}: {len(missing)} clean-named tools are not scored")
    atomizer = ToolSchemaAtomizer()
    table = {}
    fallback = []
    for fp, (noisy, _, _) in aligned.items():
        scores = clean_named.get(fp, stored[fp])
        if fp in clean_named and set(clean_named[fp]) != set(stored[fp]):
            # A Clean parameter name put back onto one noisy parameter can equal another noisy parameter's name; the
            # clean-named view then lost that property, so its atoms are not the noisy schema's (10 of 5,314 tools,
            # 2026-11-16). Such a tool keeps its stored noisy-name scores, i.e. it is as in vgc@τ.
            fallback.append(noisy["name"])
            scores = stored[fp]
        for tau in TAUS:
            table.setdefault(f"vgc_cn@{tau:g}", {})[fp] = atomizer.delete(ToolSchema(noisy),
                                                                          deletions_at(scores, tau)).to_dict()
    print(f"build: {len(clean_named) - len(fallback)} tools use clean-name scores; {len(fallback)} keep their noisy-name "
          f"scores because the name put back collides with another parameter: {', '.join(sorted(set(fallback)))}", flush=True)
    if len(fallback) > 0.01 * len(clean_named):
        raise SystemExit(f"{args.model}: {len(fallback)} of {len(clean_named)} tools fell back; expected under 1%")
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(args.model)])
    counts = {"rotbench_noisy": {}}
    for condition in table:
        rows = {}
        for task in load_tasks("rotbench_noisy", ROOT / "data"):
            view, compressed = task_view(task, condition, table)
            system, user = messages(view, compressed)
            rows[task.id] = [len(tokenizer.encode(tool_block(view, compressed))),
                             len(tokenizer.encode(system)) + len(tokenizer.encode(user))
                             + sum(len(tokenizer.encode(c)) for _, c in task.history)]
        counts["rotbench_noisy"][condition] = rows
    old = shards.load(folder, "compressed_tools_extra")
    clash = changed_entries(old, table)
    if clash:
        raise SystemExit(f"{len(clash)} existing entries would change")
    for c in old:
        table.setdefault(c, {}).update({fp: v for fp, v in old[c].items() if fp not in table[c]})
    for d, by_condition in shards.load(folder, "token_counts_extra", depth=2).items():
        for c, rows in by_condition.items():
            if d in counts and c in counts[d] and counts[d][c] != rows:
                raise SystemExit(f"token counts of {d}/{c} would change")
            counts.setdefault(d, {}).setdefault(c, rows)
    shards.write(folder, "compressed_tools_extra", table, ensure_ascii=False)
    shards.write(folder, "token_counts_extra", counts, depth=2)
    print(f"{args.model}: vgc_cn@τ for {len(aligned)} noisy tools ({len(changed)} with clean-name scores)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--phase", required=True, choices=("regenerate", "judge", "build"))
    parser.add_argument("--model", required=True)
    parser.add_argument("--judge-model", default=HYPERPARAMETERS.local_judge_model)
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    parser.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    parser.add_argument("--max-tokens", type=int, default=512)
    parser.add_argument("--timeout", type=float, default=600.0)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    args.samples = 1
    if args.phase == "build":
        return build(args)
    return run(args.phase, args)


if __name__ == "__main__":
    sys.exit(main())
