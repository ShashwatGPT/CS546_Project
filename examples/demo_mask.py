"""Show, for each kind of atom, the schema the model sees to regenerate it (mask) and the compressed schema (delete).

Run from the repo root: py examples/demo_mask.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.demo_pipeline import TOOL  # noqa: E402
from vgc import ToolSchema, ToolSchemaAtomizer  # noqa: E402

atomizer = ToolSchemaAtomizer()
schema = ToolSchema(TOOL)
atoms = atomizer.atomize(schema)
by_path = {a.path: a for a in atoms}
V = ("parameters", "properties", "visibility")

CASES = [
    ("one description sentence", by_path[("description", 1)]),
    ("a whole parameter description", by_path[V + ("description",)]),
    ("one enum value", by_path[V + ("enum", 1)]),
    ("the whole enum", by_path[V + ("enum",)]),
    ("the default", by_path[V + ("default",)]),
    ("the optional property", by_path[V]),
]


def fields(s):
    d = s.to_dict()
    vis = d["parameters"]["properties"].get("visibility", "(absent)")
    return {"description": d["description"], "visibility": vis}


print("ORIGINAL"); print(json.dumps(fields(schema), indent=2, ensure_ascii=False))
for label, atom in CASES:
    print(f"\n=== {label}  [{atom.kind}]")
    print("mask   (shown to the model to fill in):"); print(json.dumps(fields(atomizer.mask(schema, [atom])), indent=2, ensure_ascii=False))
    print("delete (the compressed schema):"); print(json.dumps(fields(atomizer.delete(schema, [atom])), indent=2, ensure_ascii=False))
