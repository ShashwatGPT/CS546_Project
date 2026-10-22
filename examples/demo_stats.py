"""Print the statistics report over a few tools.

The scores here are SYNTHETIC (a made-up mean per atom kind plus noise), only to show what the report looks like.
With a real model, take `scores = result.atom_scores` from `Pipeline.run_pipeline` instead.

Run from the repo root: py examples/demo_stats.py
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.demo_pipeline import TOOL  # noqa: E402
from tests.test_atomizer import BFCL, METATOOL, ROTBENCH  # noqa: E402
from vgc import ToolSchema, ToolSchemaAtomizer, stats  # noqa: E402
from vgc.config import tau_grid  # noqa: E402

MEAN = {"description": 0.55, "description_sentence": 0.80, "param_description": 0.70, "param_description_sentence": 0.75,
        "enum": 0.85, "enum_value": 0.90, "default": 0.90, "optional_property": 0.30}

atomizer = ToolSchemaAtomizer()
rng = random.Random(7)
entries = []
for data in (TOOL, METATOOL, BFCL, ROTBENCH):
    schema = ToolSchema(data)
    scores = {a: min(1.0, max(0.0, rng.gauss(MEAN[a.kind], 0.12))) for a in atomizer.atomize(schema)}
    entries.append((schema, scores))

print("SYNTHETIC SCORES, for illustration only\n")
print(stats.report(entries, atomizer, taus=tau_grid(1.0, 0.0, 0.1)))
