"""Run ToolQA end to end with compressed tool schemas (docs/toolqa_plan.md): the agent loop.

One episode per question: the system prompt holds the tool catalogue of the condition (examples/build_toolqa.py); the
model replies with one JSON call per step; the tool runs offline (examples/toolqa_tools.py) and its observation, cut to
2,000 characters, is appended; the episode ends when the model calls Finish, after 12 calls, or when the next prompt
would not fit the context. The answer is scored with ToolQA's exact match on the normalised answer (`correct`);
`match` also accepts a numerically equal answer (ToolQA's normaliser turns the key "14.0" into "140", so "14" fails).

Two agents (--agent):
    zero    no demonstrations, replies are the bare JSON call, 8,192-token context (the pilot of 2026-11-25);
            rows in runs_toolqa/baselines/
    react   ToolQA's own protocol: its easy demonstrations (data_toolqa/toolqa/demos.json, examples/toolqa_demos.py)
            in the system prompt after the tool catalogue, and a "thought" field before each call; 16,384-token
            context so that no condition is cut short by the window; rows in runs_toolqa/fewshot/
The demonstrations are the same text under every condition: only the tool catalogue changes.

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
import re
from pathlib import Path
import sys
import threading
import time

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
REACT = """\
You answer a question by calling functions, one call at a time. Here is a list of functions in JSON format that you \
can invoke:
{tools}

At each step reply with only one JSON object: first a short "thought" about what to do next, then the call, for \
example {{"thought": "...", "name": "function_name", "arguments": {{"param": "value"}}}}. You will then receive the \
result of the call as an observation. When you know the answer, call Finish with it. Do not add any other text.

Here are some examples:
{demos}
(END OF EXAMPLES)"""
NUM_CTX = {"zero": HYPERPARAMETERS.eval_num_ctx, "react": 16384}
NOT_JSON = ("Your reply was not a JSON function call. Reply with only one JSON object: "
            '{"name": "function_name", "arguments": {...}}.')
MULTIPLE = "You are sending multiple actions at once. Please send one action at a time."


def first_call(reply):
    """The few-shot agent's call: the first JSON object in the reply that has a "name".

    Qwen often writes the thought and the call as two objects ({"thought": ...} then {"name": ...}) and may go on to
    invent the observation and later steps. As in ReAct, only the first action counts and the rest is dropped; with
    extract_json alone the thought object was taken and the call rejected (42% of Qwen's steps in the first pilot).
    None if no object has a name."""
    text, decoder, i, thought = re.sub(r"```[a-zA-Z]*", "", reply), json.JSONDecoder(), 0, None
    while i < len(text):
        if text[i] == "{":
            try:
                value, end = decoder.raw_decode(text, i)
            except ValueError:
                i += 1
                continue
            if isinstance(value, dict) and isinstance(value.get("name"), str):
                return value if thought is None or "thought" in value else {"thought": thought, **value}
            if isinstance(value, dict) and isinstance(value.get("thought"), str):
                thought = value["thought"]
            i = end
        else:
            i += 1
    return None


def render_demos(demos):
    out = []
    for demo in demos:
        lines = ["Question: " + demo["question"]]
        for step in demo["steps"]:
            call = {k: step[k] for k in ("thought", "name", "arguments")}
            lines.append(json.dumps(call, ensure_ascii=False))
            if "observation" in step:
                lines.append("Observation: " + step["observation"])
        out.append("\n".join(lines))
    return "\n\n".join(out)


def numeric(text):
    try:
        return float(str(text).strip().replace(",", "").replace("$", "").rstrip("%").strip())
    except ValueError:
        return None


def match(answer, key) -> bool:
    """ToolQA's exact match, or both sides are numbers and equal (relative tolerance 1e-6)."""
    if exact_match(answer, key):
        return True
    a, k = numeric(answer), numeric(key)
    return a is not None and k is not None and abs(a - k) <= 1e-6 * max(1.0, abs(k))


def episode(question, tools, client, count, num_ctx, demos=None):
    env, start = Environment(), time.perf_counter()
    block = json.dumps(list(tools), ensure_ascii=False, indent=2)
    system = REACT.format(tools=block, demos=demos) if demos else SYSTEM.format(tools=block)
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
        call = first_call(reply) if demos else extract_json(reply)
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
        if demos and name is not None:  # the history keeps the one action that ran, not text the model wrote after it
            reply = json.dumps(call, ensure_ascii=False)
        turn = [{"role": "assistant", "content": reply}, {"role": "user", "content": "Observation: " + observation}]
        history += turn
        used += sum(count(m["content"]) + 4 for m in turn)
    row["correct"] = bool(row["finished"] and exact_match(row["answer"], row["key"]))
    row["match"] = bool(row["finished"] and match(row["answer"], row["key"]))
    row["seconds"] = round(time.perf_counter() - start, 2)
    if not row["match"] and row["failure"] is None:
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
    parser.add_argument("--agent", default="zero", choices=("zero", "react"))
    parser.add_argument("--out", type=Path)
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

    client = OllamaChatClient(args.model, args.base_url, timeout=args.timeout, max_tokens=REPLY_TOKENS,
                              num_ctx=NUM_CTX[args.agent])
    demos = None
    if args.agent == "react":
        demos = render_demos(json.loads((DATA / "demos.json").read_text(encoding="utf-8"))["demos"])
    out = args.out or RUNS / ("fewshot" if args.agent == "react" else "baselines")
    folder = out / slug(args.model) / f"toolqa_{args.catalogue}"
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
                row = episode(q, tools, client, count, client.num_ctx, demos)
                row.update({"condition": condition, "catalogue": args.catalogue, "agent": args.agent})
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
              f"match={sum(r.get('match', r['correct']) for r in rows) / n:.3f} "
              f"finished={sum(r['finished'] for r in rows) / n:.3f} steps={sum(r['steps'] for r in rows) / n:.2f} "
              f"schema_tokens={rows[0]['schema_tokens']} n={n}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
