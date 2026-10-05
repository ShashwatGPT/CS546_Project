"""Run the real Pipeline end to end with a toy model, to show which atoms get deleted at each tau.

The toy model "knows" only what is left in the schema it is shown, like a closed-book model:
it can rebuild a sentence from the tool name, or list enum values from the description, but it
cannot guess a side-effect claim. Swap ToyCaller / ToyJudge for real components to run on data.

Run from the repo root: py examples/demo_pipeline.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import (Compressor, Judge, Pipeline, SchemaCache, ToolCaller,  # noqa: E402
                 ToolSchema, ToolSchemaAtomizer)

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

VALUES = re.compile(r"(\w+), (\w+), or (\w+)")


def get(data, path):
    for step in path:
        data = data[step]
    return data


def original_text(schema, atom):
    """Ground truth for an atom: its sentence or whole value in the original schema."""
    if atom.span:
        return get(schema.to_dict(), atom.path[:-1])[atom.span[0]:atom.span[1]].strip()
    return get(schema.to_dict(), atom.path)


class ToyCaller(ToolCaller):
    @property
    def name(self):
        return "toy-model"

    def call(self, schema, query):
        return {"name": schema.name, "arguments": {}}

    def regenerate_closed_book(self, compressed, atom):
        vis = compressed.to_dict().get("parameters", {}).get("properties", {}).get("visibility")
        vis = vis if isinstance(vis, dict) else {}  # a masked property is a marker string

        def has(key):  # a masked value is as good as absent
            return key in vis and "[MASK" not in str(vis[key])

        text = vis.get("description", "")
        listed = VALUES.search(text)
        k, i = atom.kind, atom.path[-1]
        if k == "description":
            return "Creates a new event."
        if k == "description_sentence":
            return ["Creates a new event.", "Creates events.", "Returns the event."][i]
        if k == "param_description" and atom.path[-2] == "title":
            return "Event title."
        if k == "param_description":
            return "Visibility is default, public, or private. Defaults to default." if has("enum") and has("default") else "Sets visibility."
        if k == "param_description_sentence":
            if i == 0:
                return "Visibility is default, public, or private." if has("enum") else "Sets visibility."
            return "Defaults to default." if has("default") else "Has a default."
        if k == "enum":
            return list(listed.groups()) if listed else []
        if k == "enum_value":
            return listed.group(i + 1) if listed else "unknown"
        if k == "default":
            return "default" if "Defaults to default" in text else "none"
        return {"type": "string"}  # optional_property: nothing in the rest of the schema says what it was


def f1(a, b):
    a, b = set(re.findall(r"\w+", a.lower())), set(re.findall(r"\w+", b.lower()))
    hit = len(a & b)
    return 0.0 if not hit else 2 * hit / (len(a) + len(b))


# The toy model is a little less sure about values than about prose, so the scores differ and a slow tau sweep
# deletes the visibility description first and the enum later, instead of both at once.
CONFIDENCE = {"enum": 0.92, "default": 0.88}


class ToyJudge(Judge):
    """Exact for enums and defaults (scaled by the model's confidence), token F1 for text, key coverage for a property."""

    def score_atom(self, original, regenerated, atom):
        truth = original_text(original, atom)
        if atom.kind == "enum":
            return CONFIDENCE["enum"] * float(set(regenerated) == set(truth))
        if atom.kind == "default":
            return CONFIDENCE["default"] * float(regenerated == truth)
        if atom.kind == "enum_value":
            return float(regenerated == truth)
        if atom.kind == "optional_property":
            return len(set(regenerated) & set(truth)) / len(truth)
        return f1(regenerated, truth)


class AllAtoms(Compressor):
    def select(self, atoms, caller):
        return atoms


class DictCache(SchemaCache):
    def __init__(self):
        self.store = {}

    def get(self, model, schema):
        return self.store.get((model, schema.fingerprint()))

    def put(self, model, schema, compressed):
        self.store[(model, schema.fingerprint())] = compressed


class RecordingAtomizer(ToolSchemaAtomizer):
    """Remembers the atoms of the latest delete; with one worker that is the final choice for a tau."""

    last = None

    def delete(self, schema, atoms):
        atoms = list(atoms)
        self.last = atoms
        return super().delete(schema, atoms)


def run(taus, beam_width=4, use_beam=False):
    """{tau: (chosen atoms, compressed schema)} and the per-atom score table."""
    schema, atomizer = ToolSchema(TOOL), RecordingAtomizer()
    pipeline = Pipeline(atomizer, AllAtoms(), ToyJudge(), DictCache(), beam_width=beam_width, use_beam=use_beam)
    out, scores = {}, None
    for tau in taus:
        atomizer.last = None
        result = pipeline.run_pipeline(schema, ToyCaller(), [tau], max_workers=1)[tau]
        out[tau] = (atomizer.last or [], result.schema)
        scores = result.atom_scores
    return out, scores


if __name__ == "__main__":
    schema = ToolSchema(TOOL)
    sweep = [1.0, 0.95, 0.92, 0.9, 0.88, 0.8, 0.0]
    chosen, scores = run(sweep)
    ids = {a: i for i, a in enumerate(ToolSchemaAtomizer().atomize(schema))}
    print("PER-ATOM SCORES  s(u) = judge(model(schema minus u), u)")
    for a, s in scores.items():
        print(f"  a{ids[a]:<2} L{a.level} {a.kind:<27} {s:4.2f}  {str(original_text(schema, a))[:46]}")
    print("\nINDEPENDENT RULE (default): delete the coarsest atoms whose own score >= tau")
    for tau, (atoms, compressed) in chosen.items():
        print(f"  tau={tau:<4} deleted {[f'a{ids[a]}' for a in atoms]}   {len(schema.render())} -> {len(compressed.render())} chars")
    print("\nJOINT BEAM (use_beam=True): the same, but the whole set must also pass a joint check")
    for tau, (atoms, compressed) in run(sweep, use_beam=True)[0].items():
        print(f"  tau={tau:<4} deleted {[f'a{ids[a]}' for a in atoms]}   {len(schema.render())} -> {len(compressed.render())} chars")
