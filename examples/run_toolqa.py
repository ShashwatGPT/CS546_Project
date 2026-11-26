"""Run ToolQA end to end with compressed tool schemas (docs/toolqa_plan.md): the agent loop.

One episode per question: the system prompt holds the tool catalogue of the condition (examples/build_toolqa.py); the
model replies with one JSON call per step; the tool runs offline (examples/toolqa_tools.py) and its observation, cut to
2,000 characters, is appended; the episode ends when the model calls Finish, after 12 calls, or when the next prompt
would not fit the context. No demonstrations. The answer is scored with ToolQA's exact match on the normalised answer.

Rows (runs_toolqa/baselines/<model>/toolqa_<A|B>/<condition>.jsonl): id, domain, correct, answer, key, finished, steps
(model calls), failure (None, wrong_answer, step_cap, context_overflow or model_error), unknown_tool,
invalid_arguments, parse_errors (counts of steps), first_tool, schema_tokens (tool block, per prompt),
schema_tokens_episode (summed over the episode's prompts), prompt_tokens_episode, calls (name, arguments, start of the
observation). Resumable: finished rows are kept in <condition>.rows.tmp.

    .venv-baselines/bin/python examples/run_toolqa.py --model qwen2.5:7b-instruct-q8_0 --catalogue A \
        --conditions none vgc@0.8 --questions pilot
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
import threading

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.build_baselines import HFTokenizer
from examples.run_baselines import slug, tokenizer_label
from examples.toolqa_tools import NAMES, Environment, exact_match
from vgc import HYPERPARAMETERS
from vgc.benchmarks import extract_json
from vgc.local import OllamaChatClient

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs_toolqa")
DATA = ROOT / "data_toolqa/toolqa"
MAX_STEPS, OBSERVATION_CHARS, REPLY_TOKENS, MARGIN = 12, 2000, 512, 64
SYSTEM = """\
You answer a question by calling functions, one call at a time. Here is a list of functions in JSON format that you \
can invoke:
{tools}

At each step reply with only one JSON object for the next call, for example {{"name": "function_name", "arguments": \
{{"param": "value"}}}}. You will then receive the result of the call as an observation. When you know the answer, \
call Finish with it. Do not add any other text."""
NOT_JSON = ("Your reply was not a JSON function call. Reply with only one JSON object: "
            '{"name": "function_name", "arguments": {...}}.')
MULTIPLE = "You are sending multiple actions at once. Please send one action at a time."


def episode(question, tools, client, count, num_ctx):
    env = Environment()
    system = SYSTEM.format(tools=json.dumps(list(tools), ensure_ascii=False, indent=2))
    schema_tokens = count(json.dumps(list(tools), ensure_ascii=False, indent=2))
    fixed = count(system) + count(question["question"])
    available = {t["name"] for t in tools}
    history, calls, used = [], [], 0
    row = {"id": question["id"], "domain": question["domain"], "key": question["answer"], "answer": None,
           "finished": False, "steps": 0, "failure": None, "unknown_tool": 0, "invalid_arguments": 0, "parse_errors": 0,
           "first_tool": None, "schema_tokens": schema_tokens, "schema_tokens_episode": 0, "prompt_tokens_episode": 0}
    while row["steps"] < MAX_STEPS:
        prompt_tokens = fixed + used
        if prompt_tokens + REPLY_TOKENS + MARGIN > num_ctx:
            row["failure"] = "context_overflow"
            break
        try:
            reply = client.complete(question["question"], system=system, history=history, max_tokens=REPLY_TOKENS,
                                    purpose="toolqa")
        except RuntimeError as exc:
            if "token repeat limit" not in str(exc):
                raise
            row["failure"], row["error"] = "model_error", str(exc)[:200]
            break
        row["steps"] += 1
        row["schema_tokens_episode"] += schema_tokens
        row["prompt_tokens_episode"] += prompt_tokens
        call = extract_json(reply)
        if isinstance(call, list):
            call = call[0] if len(call) == 1 else MULTIPLE if call else None
        name = arguments = None
        if call == MULTIPLE:
            observation = MULTIPLE
            row["parse_errors"] += 1
        elif not isinstance(call, dict) or not isinstance(call.get("name"), str):
            observation = NOT_JSON
            row["parse_errors"] += 1
        else:
            name = call["name"]
            arguments = call.get("arguments", call.get("parameters", {}))
            row["first_tool"] = row["first_tool"] or name
            if name == "Finish" and isinstance(arguments, dict) and "answer" in arguments:
                row["answer"], row["finished"] = str(arguments["answer"]), True
                calls.append({"name": name, "arguments": arguments})
                break
            if name not in available:
                observation = env.call("", {})  # ToolQA's "Invalid Action" message
                row["unknown_tool"] += 1
            elif name not in NAMES:
                observation = f"The function {name} is not available for this task."
                row["unknown_tool"] += 1
            else:
                observation = env.call(name, arguments)
                row["invalid_arguments"] += observation.startswith(f"The arguments of {name} are missing")
        observation = observation[:OBSERVATION_CHARS]
        calls.append({"name": name, "arguments": arguments, "observation": observation[:300]})
        turn = [{"role": "assistant", "content": reply}, {"role": "user", "content": "Observation: " + observation}]
        history += turn
        used += sum(count(m["content"]) + 4 for m in turn)
    row["correct"] = bool(row["finished"] and exact_match(row["answer"], row["key"]))
    if not row["correct"] and row["failure"] is None:
        row["failure"] = "wrong_answer" if row["finished"] else "step_cap"
    row["calls"] = calls
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True)
    parser.add_argument("--catalogue", required=True, choices=("A", "B"))
    parser.add_argument("--conditions", nargs="+", required=True)
    parser.add_argument("--questions", default="pilot", choices=("pilot", "all"))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434"))
    parser.add_argument("--workers", type=int, default=HYPERPARAMETERS.eval_workers)
    parser.add_argument("--timeout", type=float, default=600.0)
    parser.add_argument("--out", type=Path, default=RUNS / "baselines")
    args = parser.parse_args(argv)
    catalogue = json.loads((RUNS / "catalogues" / slug(args.model) / f"{args.catalogue}.json").read_text(encoding="utf-8"))
    with (DATA / "questions_easy.jsonl").open(encoding="utf-8") as stream:
        questions = [json.loads(line) for line in stream if line.strip()]
    if args.questions == "pilot":
        keep = set(json.loads((DATA / "pilot.json").read_text()))
        questions = [q for q in questions if q["id"] in keep]
    questions = questions[:args.limit]
    tokenizer = HFTokenizer(dict(HYPERPARAMETERS.count_tokenizers)[tokenizer_label(args.model)])
    lock, cache = threading.Lock(), {}

    def count(text):
        with lock:
            if text not in cache:
                cache[text] = len(tokenizer.encode(text))
            return cache[text]

    client = OllamaChatClient(args.model, args.base_url, timeout=args.timeout, max_tokens=REPLY_TOKENS)
    folder = args.out / slug(args.model) / f"toolqa_{args.catalogue}"
    folder.mkdir(parents=True, exist_ok=True)
    for condition in args.conditions:
        path, partial = folder / f"{condition}.jsonl", folder / f"{condition}.rows.tmp"
        if path.exists() and args.questions == "pilot" and not args.limit:
            print(f"skip toolqa_{args.catalogue}/{condition} (done)")
            continue
        done = {}
        for source in (path, partial):
            if source.exists():
                for line in source.read_text(encoding="utf-8").splitlines():
                    try:
                        r = json.loads(line)
                        done[r["id"]] = r
                    except ValueError:
                        pass  # a line cut by a killed job
        tools = catalogue["conditions"][condition]
        pending = [q for q in questions if q["id"] not in done]
        write = threading.Lock()
        with partial.open("a", encoding="utf-8") as stream:
            def work(q):
                row = episode(q, tools, client, count, client.num_ctx)
                row.update({"condition": condition, "catalogue": args.catalogue})
                with write:
                    stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                    stream.flush()
                return row
            with ThreadPoolExecutor(args.workers) as pool:
                for row in pool.map(work, pending):
                    done[row["id"]] = row
        rows = [done[q["id"]] for q in questions]
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        partial.unlink()
        n = len(rows)
        print(f"{args.model} toolqa_{args.catalogue}/{condition}: success={sum(r['correct'] for r in rows) / n:.3f} "
              f"finished={sum(r['finished'] for r in rows) / n:.3f} steps={sum(r['steps'] for r in rows) / n:.2f} "
              f"schema_tokens={rows[0]['schema_tokens']} n={n}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
