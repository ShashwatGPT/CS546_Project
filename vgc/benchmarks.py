"""Downstream evaluation tasks: MetaTool tool selection, BFCL function calling, and RoTBench (Clean, first and third turn; the noisy
levels as the separate dataset rotbench_noisy).

A `Task` holds one query, the original tool schemas the model sees and the gold answer. `messages(task, tools)` builds
the (system, user) prompt for any version of those tools (original or compressed), and `score(task, reply)` returns
flat metrics. Scoring follows each benchmark's own rules where they exist:

    MetaTool   selection accuracy over the full 199-tool inventory in every prompt
    BFCL       selection (function name) and argument accuracy with BFCL's AST matching rules
    RoTBench   TS, PI and CF (tool selection, parameter identification, content filling) as in its evaluate.py

Every score also reports `parsed` (the reply had the required shape) and `hallucinated` (a tool not offered).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Sequence, Tuple

DATASETS = ("metatool", "bfcl", "rotbench", "rotbench_noisy")
METATOOL_QUERIES = "queries_1000.json"  # queries_300.json plus 700 more (examples/extend_metatool.py)
BFCL_SAMPLE = "sample_600.json"  # every simple and multiple item; sample_300.json was the first half (examples/extend_bfcl.py)
# RoTBench Clean, first turn (105) and third turn (70, examples/extend_rotbench.py). A third-turn task acts after two
# earlier steps, given as history: assistant turns as assistant messages, function results as tool messages.
ROTBENCH_FILES = ("first_turn_clean.json", "third_turn_clean.json")
# RoTBench's noisy levels (examples/extend_rotbench_noisy.py), a separate dataset so the Clean results stay as they
# are: slight, medium and heavy hold two noisy copies of each Clean item, union one, for both turns (1,225 tasks).
ROTBENCH_NOISE = ("slight", "medium", "heavy", "union")
ROTBENCH_NOISY_FILES = tuple(f"noisy/{turn}_turn_{level}.json" for level in ROTBENCH_NOISE for turn in ("first", "third"))
ROTBENCH_ROLES = {"assistant": "assistant", "function": "tool", "user": "user"}

METATOOL_PROMPT = """\
You select the one tool that best fits the user's request. The available tools, one JSON object per line:
{tools}

Reply with only JSON {{"tool": "<tool name>"}}, using a name from the list exactly as written. Do not add any other text."""

BFCL_PROMPT = """\
You are an expert in composing function calls. You are given a question and a set of possible functions. Based on \
the question, make the function call or calls that achieve its purpose. Here is a list of functions in JSON format \
that you can invoke:
{tools}

Reply with only a JSON list of the calls to make, for example [{{"name": "function_name", "arguments": {{"param": \
"value"}}}}]. Do not add any other text."""


@dataclass(frozen=True)
class Task:
    id: str
    dataset: str
    category: str
    tools: Tuple[dict, ...]
    query: str
    gold: Any
    frame: Tuple[str, str] = field(default=("", ""))  # RoTBench: system prompt text before and after the tool list
    history: Tuple[Tuple[str, str], ...] = ()  # RoTBench third turn: (role, content) after the query, before the answer


# ---------------------------------------------------------------------------------------------------- loading

def _read(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_tasks(dataset: str, data_dir: Path, limit: int | None = None) -> List[Task]:
    """Load the committed sample for `dataset` from `data_dir` (the repo's data/ folder)."""
    data_dir = Path(data_dir)
    if dataset == "metatool":
        catalog = _read(data_dir / "metatool/plugin_des.json")
        tools = tuple({"name": name, "description": catalog[name]} for name in sorted(catalog))
        tasks = [Task(q["id"], "metatool", "single_tool", tools, q["query"], q["tool"])
                 for q in _read(data_dir / "metatool" / METATOOL_QUERIES)]
    elif dataset == "bfcl":
        tasks = [Task(item["id"], "bfcl", item["category"], tuple(item["function"]),
                      "\n".join(m["content"] for turn in item["question"] for m in turn if m["role"] == "user"),
                      item["ground_truth"])
                 for item in _read(data_dir / "bfcl" / BFCL_SAMPLE)]
    elif dataset in ("rotbench", "rotbench_noisy"):
        tasks = []
        for name in ROTBENCH_FILES if dataset == "rotbench" else ROTBENCH_NOISY_FILES:
            # Clean: rotbench_<i> and rotbench_t3_<i>, category <scenario> or turn3/<scenario>. Noisy: the level
            # follows rotbench_ in the id and leads the category, e.g. rotbench_t3_heavy_4, heavy/turn3/TG.
            third = Path(name).name.startswith("third_turn")
            level = Path(name).stem.split("_")[-1] if dataset == "rotbench_noisy" else ""
            for i, item in enumerate(_read(data_dir / "rotbench" / name)):
                turns = item["conversations"]
                system, user, answer = turns[0]["value"], turns[1]["value"], turns[-1]["value"]
                history = tuple((ROTBENCH_ROLES[t["from"]], t["value"]) for t in turns[2:-1])
                start = system.index("[")
                tools, end = json.JSONDecoder().raw_decode(system, start)
                category = f"turn3/{item['scenario']}" if third else item["scenario"]
                tasks.append(Task("rotbench_" + "t3_" * third + (f"{level}_" if level else "") + str(i), dataset,
                                  f"{level}/{category}" if level else category, tuple(tools), user,
                                  answer, (system[:start], system[end:]), history))
    else:
        raise ValueError(f"Unknown dataset: {dataset!r}")
    return tasks[:limit] if limit else tasks


# ---------------------------------------------------------------------------------------------------- prompts

def tool_block(task: Task, tools: Sequence[dict]) -> str:
    """The tool definitions exactly as they appear in the prompt; what compression shrinks."""
    if task.dataset == "metatool":
        return "\n".join(json.dumps(t, ensure_ascii=False) for t in tools)
    if task.dataset == "bfcl":
        return json.dumps(list(tools), ensure_ascii=False, indent=2)
    return json.dumps(list(tools))


def messages(task: Task, tools: Sequence[dict]) -> Tuple[str, str]:
    """(system, user) for `task` with `tools` in place of the original schemas."""
    block = tool_block(task, tools)
    if task.dataset == "metatool":
        return METATOOL_PROMPT.format(tools=block), task.query
    if task.dataset == "bfcl":
        return BFCL_PROMPT.format(tools=block), task.query
    return task.frame[0] + block + task.frame[1], task.query


def history_messages(task: Task) -> List[dict]:
    """The conversation between the query and the turn to predict, as chat messages (empty for single-turn tasks)."""
    return [{"role": role, "content": content} for role, content in task.history]


# ---------------------------------------------------------------------------------------------------- parsing

def extract_json(reply: str):
    """The first JSON value in a reply, allowing Markdown fences and surrounding text; None if there is none."""
    text = re.sub(r"```[a-zA-Z]*", "", reply).strip()
    for i, char in enumerate(text):
        if char in "[{":
            try:
                return json.JSONDecoder().raw_decode(text, i)[0]
            except ValueError:
                continue
    return None


def score(task: Task, reply: str) -> Dict[str, Any]:
    """Flat metrics for one reply; every metric is a bool so it averages to an accuracy."""
    names = {t["name"] for t in task.tools}
    if task.dataset == "metatool":
        return score_metatool(reply, task.gold, names)
    if task.dataset == "bfcl":
        return score_bfcl(reply, task.gold, task.tools)
    return score_rotbench(reply, task.gold, names)


def score_metatool(reply: str, gold: str, names) -> Dict[str, Any]:
    value = extract_json(reply)
    selected = value.get("tool") if isinstance(value, dict) else None
    parsed = isinstance(selected, str)
    if not parsed:  # a bare tool name is still a selection
        bare = reply.strip().strip("`\"' .")
        selected, parsed = (bare, False) if bare in names else (None, False)
    return {"selection": selected == gold, "parsed": parsed,
            "hallucinated": selected is not None and selected not in names, "selected": selected}


# ---------------------------------------------------------------------------------------------------- BFCL

def _bfcl_string(text: str) -> str:
    """BFCL's string standardization: case and the characters ` ,./-_*^` are ignored."""
    return re.sub(r"[ ,./\-_*^]", "", text).lower()


def bfcl_value(value, allowed, kind: str | None = None) -> bool:
    """True if `value` matches one allowed value; nested dicts map each key to a list of allowed values."""
    if isinstance(allowed, bool) or isinstance(value, bool):
        return isinstance(allowed, bool) and isinstance(value, bool) and value == allowed
    if isinstance(allowed, (int, float)) and isinstance(value, (int, float)):
        return (not isinstance(value, float) or kind != "integer") and value == allowed
    if isinstance(allowed, str) and isinstance(value, str):
        return _bfcl_string(value) == _bfcl_string(allowed)
    if isinstance(allowed, list) and isinstance(value, list):
        return len(value) == len(allowed) and all(bfcl_value(v, a) for v, a in zip(value, allowed))
    if isinstance(allowed, dict) and isinstance(value, dict):
        return bfcl_arguments(value, allowed, {})
    return False


def bfcl_arguments(arguments: dict, expected: dict, properties: dict) -> bool:
    """Every expected parameter matches or is legitimately omitted (`""` allowed), and no unknown parameter is given."""
    if any(key not in expected for key in arguments):
        return False
    for key, allowed in expected.items():
        if key not in arguments:
            if "" not in allowed:
                return False
            continue
        kind = (properties.get(key) or {}).get("type")
        if not any(a != "" and bfcl_value(arguments[key], a, kind) for a in allowed):
            return False
    return True


def bfcl_error(arguments: dict, expected: dict, properties: dict) -> str | None:
    """Why `bfcl_arguments` fails, checked in this order: an unexpected parameter, a missing required one, a value."""
    if any(key not in expected for key in arguments):
        return "unexpected_param"
    if any(key not in arguments and "" not in allowed for key, allowed in expected.items()):
        return "missing_param"
    return None if bfcl_arguments(arguments, expected, properties) else "wrong_value"


def score_bfcl(reply: str, gold: List[dict], functions: Sequence[dict]) -> Dict[str, Any]:
    value = extract_json(reply)
    calls = [value] if isinstance(value, dict) else value
    parsed = (isinstance(calls, list) and bool(calls) and all(isinstance(c, dict) and isinstance(c.get("name"), str)
                                                               and isinstance(c.get("arguments", c.get("parameters", {})), dict)
                                                               for c in calls))
    if not parsed:
        return {"selection": False, "arguments": False, "parsed": False, "hallucinated": False, "selected": None,
                "arg_error": "unparsed"}
    names = {f["name"]: f for f in functions}
    gold_name, expected = next(iter(gold[0].items()))
    selected = calls[0]["name"]
    arguments = calls[0].get("arguments", calls[0].get("parameters", {}))
    properties = names.get(gold_name, {}).get("parameters", {}).get("properties", {})
    if selected != gold_name:
        error = "wrong_function"
    elif len(calls) != len(gold):
        error = "call_count"
    else:
        error = bfcl_error(arguments, expected, properties)
    return {"selection": selected == gold_name, "arguments": error is None, "parsed": True,
            "hallucinated": any(c["name"] not in names for c in calls), "selected": selected, "arg_error": error}


# ---------------------------------------------------------------------------------------------------- RoTBench

def rotbench_action(text: str):
    """(action, action input) from `Action: ...` and `Action Input: {...}`; the input is None if it is not a dict."""
    start, middle = text.find("Action:"), text.find("Action Input:")
    if start == -1 or middle == -1 or middle < start:
        return None, None
    action = text[start + len("Action:"):middle].strip()
    rest = text[middle + len("Action Input:"):].lstrip()
    try:
        value = json.JSONDecoder().raw_decode(rest)[0]
    except ValueError:
        return action, None
    return action, value if isinstance(value, dict) else None


def score_rotbench(reply: str, answers: Sequence[str], names) -> Dict[str, Any]:
    """TS, PI and CF under RoTBench's rules: any listed answer may match; an empty action input scores nothing;
    answer parameters given as "None" are ignored for CF; `finish` and `ask_to_user` need no content match."""
    action, arguments = rotbench_action(reply)
    ts = pi = cf = False
    if arguments:  # RoTBench skips an empty or unparsable action input
        for answer in answers:
            gold_action, gold_args = rotbench_action(answer)
            if gold_action != action or gold_args is None:
                continue
            ts = True
            if gold_args.keys() != arguments.keys():
                continue
            pi = True
            if gold_action in {"finish", "ask_to_user"}:
                cf = True
                break
            ignored = {k for k, v in gold_args.items() if v == "None"}
            if ({k: v for k, v in gold_args.items() if k not in ignored}
                    == {k: v for k, v in arguments.items() if k not in ignored}):
                cf = True
                break
    return {"ts": ts, "pi": pi, "cf": cf, "parsed": action is not None and arguments is not None,
            "hallucinated": action is not None and action not in names, "selected": action}


METRICS = {"metatool": ("selection",), "bfcl": ("selection", "arguments"), "rotbench": ("ts", "pi", "cf"),
           "rotbench_noisy": ("ts", "pi", "cf")}
