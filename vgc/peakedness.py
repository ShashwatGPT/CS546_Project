"""Peakedness of a tool's name (paper, Appendix A; RQ3).

Dong et al. (2024) define peakedness as a sampling-consistency statistic: draw N samples at temperature t and measure
how many fall within a normalized edit distance α of the greedy output. Lee et al. (2026) apply it to tool names. Here
the model sees a tool's definition with the name removed and is asked to name it, so a peaked distribution means the
model has a strong prior for what such a tool is called.

    peakedness       share of the N samples within α (normalized edit distance) of the greedy name   (Dong et al.)
    name_agreement   share of the N samples within α of the tool's actual name                        (familiarity)
    exact_name       share of the N samples equal to the actual name after normalization

Normalization lowercases and drops everything but letters and digits, so `get_weather`, `getWeather` and
`Get Weather` compare equal. Distances are divided by the longer string's length.
"""
from __future__ import annotations

import json
import re
from typing import Dict, Sequence

from .config import HYPERPARAMETERS

PROMPT = """\
Below is a tool definition with its name removed. Reply with only the name you would give this tool, as a single \
identifier such as get_weather. Do not explain.

Tool definition (JSON):
{schema}"""


def name_prompt(tool: dict) -> str:
    """The naming prompt: the tool definition without its name."""
    anonymous = {k: v for k, v in tool.items() if k != "name"}
    return PROMPT.format(schema=json.dumps(anonymous, ensure_ascii=False, indent=2))


def normalize(name: str) -> str:
    """Lowercase letters and digits only; the first line and first token of a reply."""
    first = name.strip().splitlines()[0] if name.strip() else ""
    first = first.strip("`\"' .").split()[0] if first.strip("`\"' .") else ""
    return re.sub(r"[^a-z0-9]", "", first.lower())


def edit_distance(a: str, b: str) -> int:
    """Levenshtein distance."""
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def close(a: str, b: str, alpha: float) -> bool:
    """Normalized edit distance at most `alpha`; two empty strings are close."""
    longest = max(len(a), len(b))
    return longest == 0 or edit_distance(a, b) / longest <= alpha


def peakedness(samples: Sequence[str], greedy: str, actual: str,
               alpha: float = HYPERPARAMETERS.peakedness_epsilon) -> Dict[str, float]:
    """The three statistics for one tool from raw model replies."""
    if not samples:
        raise ValueError("need at least one sample")
    names = [normalize(s) for s in samples]
    greedy, actual = normalize(greedy), normalize(actual)
    n = len(names)
    return {"peakedness": sum(close(s, greedy, alpha) for s in names) / n,
            "name_agreement": sum(close(s, actual, alpha) for s in names) / n,
            "exact_name": sum(s == actual for s in names) / n,
            "greedy_matches_name": float(close(greedy, actual, alpha)),
            "distinct_names": len(set(names))}
