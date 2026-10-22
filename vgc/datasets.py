"""Load MetaTool's native plugin_des.json name-to-description catalog."""
from __future__ import annotations

import random
from pathlib import Path

from .tool_schema import ToolSchema
from .config import HYPERPARAMETERS
from .validation import positive_integer, strict_json_loads


def load_metatool(path: str | Path, limit: int | None = HYPERPARAMETERS.metatool_sample_size,
                  seed: int = HYPERPARAMETERS.metatool_sample_seed) -> list[ToolSchema]:
    """Validate the catalog and sample unique tools reproducibly, independent of JSON key order.

    `limit=None` loads all tools. This loads schemas only, not MetaTool queries or labels.
    """
    return parse_metatool(Path(path).read_bytes(), limit, seed)


def parse_metatool(raw: str | bytes, limit: int | None = HYPERPARAMETERS.metatool_sample_size,
                   seed: int = HYPERPARAMETERS.metatool_sample_seed) -> list[ToolSchema]:
    """Load an already-read catalog, so provenance can hash the exact bytes sampled."""
    if limit is not None:
        positive_integer(limit, "limit")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    data = strict_json_loads(raw)
    if not isinstance(data, dict) or not data:
        raise ValueError("MetaTool catalog must be a nonempty object mapping tool names to descriptions")
    for name, description in data.items():
        if not isinstance(name, str) or not name.strip() or not isinstance(description, str) or not description.strip():
            raise ValueError(f"Invalid MetaTool name or description: {name!r}")
    names = sorted(data)
    if limit is not None and limit < len(names):
        names = sorted(random.Random(seed).sample(names, limit))
    return [ToolSchema({"name": name, "description": data[name]}) for name in names]
