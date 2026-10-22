"""Print a tool schema and several versions of it with atoms deleted, as the compressed schema would be.

Run from the repo root: py examples/demo_atomizer.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import ToolSchema, ToolSchemaAtomizer, children_of  # noqa: E402

TOOL = {
    "name": "create_event",
    "description": "Creates a new event. Does not send invites. Returns the event id.",
    "parameters": {
        "type": "object",
        "required": ["title"],
        "properties": {
            "title": {"type": "string", "description": "Event title."},
            "visibility": {
                "type": "string",
                "enum": ["default", "public", "private"],
                "description": "Visibility is default, public, or private. Defaults to default.",
                "default": "default",
            },
        },
    },
}

atomizer = ToolSchemaAtomizer()
schema = ToolSchema(TOOL)
atoms = atomizer.atomize(schema)
by_path = {a.path: a for a in atoms}
V = ("parameters", "properties", "visibility")


def show(title, s):
    print(f"\n### {title}  ({len(s.render())} chars)")
    print(json.dumps(s.to_dict(), indent=2))


ids = {a.path: i for i, a in enumerate(atoms)}
print("ATOMS (id, level, kind, path)")
for i, a in enumerate(atoms):
    print(f"  a{i:<2} L{a.level} {a.kind:<27} {'/'.join(map(str, a.path))}")

show("ORIGINAL", schema)

# Each run deletes the listed atoms; the label names them by id, so it cannot drift from what is deleted.
runs = [
    [("description", 1)],
    [V + ("enum", 1)],
    [V + ("description",)],
    [V + ("default",)],
    [V],
    [("description", 1), V + ("enum",), V + ("default",)],
]
for paths in runs:
    chosen = [by_path[p] for p in paths]
    names = ", ".join(f"a{ids[p]} {by_path[p].kind}" for p in paths)
    show(f"DELETE {names}", atomizer.delete(schema, chosen))
print("\nDeleting an optional property (a5) keeps its key and type and removes the rest; every other atom is removed wholly.")
print("For the masked view the model sees when it regenerates an atom, run examples/demo_mask.py.")
