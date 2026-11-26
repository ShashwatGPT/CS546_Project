"""Evaluate the paper's baselines (no compression, first-k and last-k truncation, LLMLingua-2) with a local Ollama model.

Standard library only; the compressed descriptions and token counts come from examples/build_baselines.py. Each
(model, dataset, condition) is written to runs/baselines/<model>/<dataset>/<condition>.jsonl with one row per task:
the metrics, the reply, server token counts and timings, and the schema tokens. Finished files are skipped, so an
interrupted run resumes where it stopped. Summarize with examples/summarize_baselines.py. `--conditions vgc@0.8 ...`
evaluates VGC's compressed schemas (runs/vgc/<model>/) through exactly the same prompts and scorers; so do
`vgc_text@τ` and the RQ1 ablations `drop_<kind>`.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
import dataclasses
import fcntl
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time
from urllib.request import urlopen

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_vgc import repair_tail
from vgc import HYPERPARAMETERS, OllamaChatClient
from vgc import shards
from vgc.baselines import HIST_METHODS, TABLE_METHODS, apply_table, conditions, map_descriptions, parse_condition
from vgc.benchmarks import DATASETS, history_messages, load_tasks, messages, score

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")  # benchmark files; Exp 26 reads data_heldout
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")  # results root; another setting writes its own (e.g. runs_campuscluster)


def slug(model: str) -> str:
    return model.replace(":", "_").replace("/", "_")


def tokenizer_label(model: str) -> str:
    return "llama3.1" if "llama" in model.lower() else "qwen2.5"


def server_info(base_url: str, model: str) -> dict:
    """Ollama version, the model's digest and quantization, the machine and the repo commit, for reproducibility."""
    def get(path, body=None):
        data = None if body is None else json.dumps(body).encode()
        with urlopen(base_url + path, data=data, timeout=30) as response:
            return json.loads(response.read())
    tags = {m["name"]: m for m in get("/api/tags")["models"]}
    show = get("/api/show", {"model": model})
    def sh(*cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, check=True, cwd=ROOT).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None
    return {"ollama_version": get("/api/version").get("version"), "model": model,
            "digest": tags.get(model, {}).get("digest"), "details": show.get("details"),
            "machine": {"platform": platform.platform(), "cpu": sh("sysctl", "-n", "machdep.cpu.brand_string"),
                        "memory_bytes": sh("sysctl", "-n", "hw.memsize")},
            "git_commit": sh("git", "rev-parse", "HEAD"), "git_dirty": bool(sh("git", "status", "--porcelain", "--", "vgc", "examples"))}


def called_tools(task) -> set:
    """Names of the tools the assistant called in a RoTBench task's history (`Action: <name>`)."""
    return {m.group(1) for role, content in task.history if role == "assistant"
            for m in re.finditer(r"Action:\s*([A-Za-z0-9_.\-]+)", content)}


def task_tools(task, condition: str, table) -> list:
    """The task's tools under `condition`; hist_* conditions keep the tools called in the history as they are (E14)."""
    method, _ = parse_condition(condition)
    if method in HIST_METHODS:
        called, inner = called_tools(task), condition[len("hist_"):]
        return [copy.deepcopy(t) if t["name"] in called else apply_table(t, inner, table) for t in task.tools]
    return [apply_table(tool, condition, table) for tool in task.tools]


_BM25, _DENSE = {}, {}


def name_patterns(name: str):
    """Regexes for mentions of a tool name in text: the name itself and, for a camel-case or underscore name, its words
    as a phrase ("ResearchHelper" -> "research helper"); case-insensitive, not inside a longer word."""
    split = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|[_\-]+", " ", name).split()
    phrases = [r"[\s_\-]*".join(map(re.escape, split))] if len(split) > 1 else []
    return [re.compile(rf"(?<![A-Za-z0-9]){p}(?![A-Za-z0-9])", re.IGNORECASE) for p in phrases + [re.escape(name)]]


def scrub_name(tool: dict, name: str, new: str):
    """(`tool` with mentions of `name` in its descriptions replaced by `new`, how many were replaced) for E16."""
    count = [0]

    def replace(text):
        for pattern in name_patterns(name):
            text, n = pattern.subn(new, text)
            count[0] += n
        return text

    return map_descriptions(tool, replace), count[0]


def task_view(task, condition: str, table):
    """(task, tools) as the model sees them under `condition`: E16 opaque names and E22 BM25 retrieval change the task
    itself (its tool list and, for opaque names, its gold); every other condition only compresses the schemas."""
    method, _ = parse_condition(condition)
    if method in ("opaque", "opaque_scrub"):
        tools = task_tools(task, condition[len(method) + 1:], table)
        rename = {t["name"]: f"tool_{i}" for i, t in enumerate(task.tools, 1)}
        if method == "opaque_scrub":  # the name inside the tool's own descriptions too
            tools = [scrub_name(t, t["name"], rename[t["name"]])[0] for t in tools]
        tools = [{**t, "name": rename[t["name"]]} for t in tools]
        if isinstance(task.gold, str):
            gold = rename.get(task.gold, task.gold)
        else:
            gold = [{rename.get(name, name): args for name, args in call.items()} for call in task.gold]
        return dataclasses.replace(task, tools=tuple(tools), gold=gold), tools
    if method in ("bm25top", "dense"):
        k, _, inner = condition[len(method):].partition("_")
        if method == "bm25top":
            from examples.score_contrast import BM25, query_words
            key = tuple(t["name"] for t in task.tools)
            if key not in _BM25:
                _BM25[key] = BM25(task.tools)
            keep = _BM25[key].rank(query_words(task.query))[:int(k)]
        else:
            # top 10 from dense_retrieval.json; deeper k (Exp 10, 2026-11-15) from dense_retrieval_40.json
            name = "dense_retrieval.json" if int(k) <= 10 else "dense_retrieval_40.json"
            if name not in _DENSE:
                _DENSE[name] = json.loads((RUNS / "text_baselines" / name).read_text())["ranking"]
            keep = _DENSE[name][task.id][:int(k)]
        subset = [t for name in keep for t in task.tools if t["name"] == name]
        view = dataclasses.replace(task, tools=tuple(subset))
        return view, task_tools(view, inner or "none", table)
    return task, task_tools(task, condition, table)


def run_condition(client: OllamaChatClient, tasks, dataset: str, condition: str, table, counts, workers: int,
                  checkpoint: Path = None):
    """Rows for `tasks`; each finished row is also appended to `checkpoint`, if given, so a killed run can resume."""
    budget = dict(HYPERPARAMETERS.eval_max_tokens)[dataset]

    def one(task):
        view, tools = task_view(task, condition, table)
        system, user = messages(view, tools)
        purpose = f"{dataset}/{condition}/{task.id}"
        start = time.perf_counter()
        error, reply = None, ""
        try:
            reply = client.complete(user, purpose=purpose, system=system, max_tokens=budget,
                                    history=history_messages(task))
        except RuntimeError as exc:
            error = str(exc)
        wall = time.perf_counter() - start
        with client._lock:
            record = next(r for r in reversed(client.records) if r["purpose"] == purpose)
            client.records.remove(record)
        timing = record.get("timing") or {}
        schema_tokens, prompt_tokens = counts[task.id]
        return {"id": task.id, "category": task.category, **score(view, reply), "reply": reply,
                "status": record["status"], "error": error, "wall_s": round(wall, 4),
                "server_prompt_tokens": (record.get("usage") or {}).get("prompt_tokens"),
                "completion_tokens": (record.get("usage") or {}).get("completion_tokens"),
                **{f"{k}_ms": round(v / 1e6, 2) if isinstance(v, int) else None for k, v in timing.items()},
                "schema_tokens": schema_tokens, "prompt_tokens": prompt_tokens}

    def checkpointed(task):
        row = one(task)
        with client._lock, checkpoint.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        return row

    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(one if checkpoint is None else checkpointed, tasks))


def read_rows(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Ollama model tag, e.g. qwen2.5:7b-instruct-q8_0")
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    parser.add_argument("--datasets", nargs="+", default=list(DATASETS), choices=DATASETS)
    parser.add_argument("--conditions", nargs="+", default=conditions())
    parser.add_argument("--limit", type=int, help="First N tasks per dataset (for smoke tests)")
    parser.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    parser.add_argument("--timeout", type=float, default=600.0)
    parser.add_argument("--out", type=Path, default=RUNS / "baselines")
    parser.add_argument("--server-settings", default=os.environ.get("VGC_OLLAMA_SETTINGS"),
                        help="How `ollama serve` was started (its environment is not visible to this client)")
    args = parser.parse_args(argv)
    baselines = DATA / "baselines"
    table = json.loads((baselines / "compressed_text.json").read_text(encoding="utf-8"))
    counts = json.loads((baselines / "token_counts.json").read_text())[tokenizer_label(args.model)]
    extra = RUNS / "text_baselines"  # E24 selective_context@r (examples/build_selective_context.py)
    # E24 selective_context@r, and the Exp 8 r = 0.9 baselines (examples/build_light_baselines.py)
    if any(parse_condition(c)[0] == "selective_context" or c not in table for c in args.conditions
           if parse_condition(c)[0] in ("first", "last", "llmlingua2", "selective_context")):
        table.update(json.loads((extra / "compressed_text_extra.json").read_text(encoding="utf-8")))
        for dataset, by_condition in json.loads((extra / "token_counts_extra.json").read_text())[
                tokenizer_label(args.model)].items():
            counts[dataset].update(by_condition)
    if any(parse_condition(c)[0] in TABLE_METHODS for c in args.conditions):
        # VGC's schemas are scored with this model, so they live with its scores (examples/score_vgc.py,
        # examples/build_vgc.py) rather than in data/baselines.
        vgc_dir = RUNS / "vgc" / slug(args.model)
        table.update(json.loads((vgc_dir / "compressed_tools.json").read_text(encoding="utf-8")))
        for dataset, by_condition in json.loads((vgc_dir / "token_counts.json").read_text()).items():
            counts[dataset].update(by_condition)
        # tier-1 controls and later tables (examples/build_tier1.py), over numbered shards (vgc/shards.py)
        table.update(shards.load(vgc_dir, "compressed_tools_extra"))
        for dataset, by_condition in shards.load(vgc_dir, "token_counts_extra", depth=2).items():
            counts[dataset].update(by_condition)
    client =OllamaChatClient(args.model, args.base_url, timeout=args.timeout, max_tokens=512)
    out = args.out / slug(args.model)
    out.mkdir(parents=True, exist_ok=True)
    meta_path = out / "run_meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {"runs": []}
    meta["server"] = server_info(args.base_url, args.model)
    meta["settings"] = {"temperature": client.temperature, "seed": client.seed, "num_ctx": client.num_ctx,
                        "max_tokens": dict(HYPERPARAMETERS.eval_max_tokens), "workers": args.workers,
                        "tokenizer": tokenizer_label(args.model),
                        "server_settings": args.server_settings}
    for dataset in args.datasets:
        tasks = load_tasks(dataset, DATA, args.limit)
        for condition in args.conditions:
            path = out / dataset / f"{condition}.jsonl"
            ids = {t.id for t in tasks}
            kept = {r["id"]: r for r in read_rows(path) if r["id"] in ids}
            if len(kept) == len(tasks):
                print(f"skip {dataset}/{condition} (done)", flush=True)
                continue
            # Tasks already in the file are kept (greedy, fixed seed), so a grown sample only runs the new ones.
            # Rows finished by an interrupted run of this condition are in its checkpoint and are kept too.
            partial = path.with_suffix(".rows.tmp")
            repair_tail(partial)
            resumed = {r["id"]: r for r in read_rows(partial) if r["id"] in ids and r["id"] not in kept}
            if resumed:
                print(f"resume {dataset}/{condition}: {len(resumed)} rows from {partial.name}", flush=True)
            path.parent.mkdir(parents=True, exist_ok=True)
            start = time.perf_counter()
            new = list(resumed.values()) + run_condition(
                client, [t for t in tasks if t.id not in kept and t.id not in resumed], dataset, condition, table,
                counts[dataset][condition], args.workers, checkpoint=partial)
            by_id = {**kept, **{r["id"]: r for r in new}}
            rows = [by_id[t.id] for t in tasks]
            seconds = time.perf_counter() - start
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(".tmp")
            temporary.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
            temporary.replace(path)
            partial.unlink(missing_ok=True)
            errors = sum(r["error"] is not None for r in new)
            main_metric = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}[dataset]
            accuracy = sum(r[main_metric] for r in rows) / len(rows)
            print(f"{args.model} {dataset}/{condition}: {main_metric}={accuracy:.3f} errors={errors} "
                  f"{seconds:.0f}s", flush=True)
            run = {"dataset": dataset, "condition": condition, "tasks": len(rows), "new_tasks": len(new),
                   "errors": errors, "seconds": round(seconds, 1), "finished": datetime.now(timezone.utc).isoformat()}
            if os.environ.get("SLURM_JOB_ID"):  # a cluster job: where this condition ran (the GPU may differ per job)
                run["slurm"] = {"job": os.environ["SLURM_JOB_ID"], "node": platform.node(),
                                "partition": os.environ.get("SLURM_JOB_PARTITION"), "gpu": os.environ.get("VGC_GPU")}
            # Several jobs may run conditions of one model at once (runs_campuscluster), so re-read the file under a
            # lock and add this run to what is there now; one process alone writes exactly what it wrote before.
            with meta_path.open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                text = meta_path.read_text()
                meta["runs"] = json.loads(text)["runs"] if text.strip() else []
                meta["runs"].append(run)
                meta_path.write_text(json.dumps(meta, indent=2) + "\n")
            if errors == len(new):
                raise SystemExit(f"every request failed: {new[0]['error']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
