"""Print a tool schema and several ablated versions of it.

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


print("ATOMS (id, level, kind, path)")
for i, a in enumerate(atoms):
    print(f"  a{i:<2} L{a.level} {a.kind:<27} {'/'.join(map(str, a.path))}")

show("ORIGINAL", schema)
runs = [
    ("ABLATE a1: description sentence 'Does not send invites.'", [atoms[2]]),
    ("ABLATE enum value 'public'", [by_path[V + ("enum", 1)]]),
    ("ABLATE visibility param description (whole)", [by_path[V + ("description",)]]),
    ("ABLATE default", [by_path[V + ("default",)]]),
    ("ABLATE optional property 'visibility' (whole subtree)", [by_path[V]]),
    ("ABLATE jointly: sentence 'Does not send invites.' + enum + default",
     [atoms[2], by_path[V + ("enum",)], by_path[V + ("default",)]]),
]
for label, chosen in runs:
    show(label, atomizer.delete(schema, chosen))
