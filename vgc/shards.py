"""Tables split over numbered files (shards), so that no committed file passes GitHub's 100 MB limit.

A table `<stem>` lives in <stem>.json, <stem>2.json, <stem>3.json, ... in one folder. Its keys are the top-level keys
(depth 1, e.g. a condition of compressed_tools_extra) or the key paths `depth` levels down (depth 2, (dataset,
condition) of token_counts_extra); each key lives in exactly one shard. `load` merges every shard in numeric order and
refuses a key found in two. `write` keeps each key in the shard that has it, rewrites only the shards whose content
changed (the others keep their bytes), and adds new keys to the newest shard, or starts the next one once the newest
would pass `limit` bytes. Keys a write does not mention are kept. Standard library only.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

LIMIT = 80_000_000  # bytes per shard, well under GitHub's 100 MB


def paths(folder, stem):
    """The shards of `stem` in `folder`, in order (<stem>.json first, then <stem>2.json, ...)."""
    pattern = re.compile(re.escape(stem) + r"([2-9]|[1-9]\d+)?\.json")
    found = [(int(m.group(1) or 1), p) for p in Path(folder).glob(f"{stem}*.json")
             for m in [pattern.fullmatch(p.name)] if m]
    return [p for _, p in sorted(found)]


def _leaves(data, depth):
    if depth == 1:
        for key, value in data.items():
            yield (key,), value
    else:
        for key, sub in data.items():
            for rest, value in _leaves(sub, depth - 1):
                yield (key,) + rest, value


def _nest(items):
    out = {}
    for key, value in items:
        node = out
        for k in key[:-1]:
            node = node.setdefault(k, {})
        node[key[-1]] = value
    return out


def _read(folder, stem, depth):
    """[(path, {key path: value})] per shard; a key in two shards is an error."""
    shards, owner = [], {}
    for path in paths(folder, stem):
        flat = dict(_leaves(json.loads(path.read_text(encoding="utf-8")), depth))
        for key in flat:
            if key in owner:
                raise ValueError(f"{'/'.join(key)} is in both {owner[key].name} and {path.name} ({folder})")
            owner[key] = path
        shards.append((path, flat))
    return shards


def load(folder, stem, depth=1):
    """Every shard of `stem` merged into one table ({} when there is none)."""
    return _nest((k, v) for _, flat in _read(folder, stem, depth) for k, v in flat.items())


def write(folder, stem, data, depth=1, limit=LIMIT, **json_kwargs):
    """Merge `data` into the shards of `stem` (see the module docstring); returns the paths rewritten."""
    folder = Path(folder)
    shards = _read(folder, stem, depth)
    owner = {key: i for i, (_, flat) in enumerate(shards) for key in flat}
    changed, new = set(), []
    for key, value in _leaves(data, depth):
        if key in owner:
            if shards[owner[key]][1][key] != value:
                shards[owner[key]][1][key] = value
                changed.add(owner[key])
        else:
            new.append((key, value))
    if new:
        if not shards:
            shards.append((folder / f"{stem}.json", {}))
        i = len(shards) - 1
        size = shards[i][0].stat().st_size if shards[i][0].exists() else 0
        for key, value in new:
            add = len(json.dumps({key[-1]: value}, **json_kwargs).encode())
            if shards[i][1] and size + add > limit:
                shards.append((folder / f"{stem}{len(shards) + 1}.json", {}))
                i, size = i + 1, 0
            shards[i][1][key] = value
            size += add
            changed.add(i)
    for i in sorted(changed):
        path, flat = shards[i]
        temporary = path.with_suffix(".tmp")  # atomic: run units read these tables while a build may run
        temporary.write_text(json.dumps(_nest(flat.items()), **json_kwargs) + "\n", encoding="utf-8")
        temporary.replace(path)
    return [shards[i][0] for i in sorted(changed)]
