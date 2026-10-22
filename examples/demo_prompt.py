"""Print the closed-book regeneration prompt for a few atoms, and parse a sample reply.

Run from the repo root: py examples/demo_prompt.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.demo_pipeline import TOOL  # noqa: E402
from vgc import ToolSchema, ToolSchemaAtomizer, closed_book_prompt, parse_regeneration  # noqa: E402

atomizer = ToolSchemaAtomizer()
schema = ToolSchema(TOOL)
by_path = {a.path: a for a in atomizer.atomize(schema)}
V = ("parameters", "properties", "visibility")

for label, atom, reply in [
    ("a description sentence", by_path[("description", 1)], '"Does not send invites."'),
    ("one enum value", by_path[V + ("enum", 1)], "```json\n\"public\"\n```"),
]:
    print(f"{'=' * 20} PROMPT for {label}")
    print(closed_book_prompt(atomizer.mask(schema, [atom]), atom, atomizer.marker(atom)))
    print(f"\n{'-' * 20} model reply {reply!r} parses to {parse_regeneration(reply, atom)!r}\n")
