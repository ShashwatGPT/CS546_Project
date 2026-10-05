"""Run: python3 -m unittest test_vgc.py

PipelineTest drives the fixed workflow with fake components.
The component specs are skipped until the concrete classes are implemented.
"""
import json
import unittest

from vgc import Atom, Atomizer, Compressor, InMemoryCache, Judge, Pipeline, Schema, SchemaCache, SchemaJudge, ToolCaller, ToolSchema, ToolSchemaAtomizer

TODO = unittest.skip("not implemented yet")


# ---------- fake components: one atom per top-level key except the name ----------

class FakeSchema(Schema):
    def __init__(self, data):
        self.data = data

    @property
    def name(self):
        return self.data["name"]

    def to_dict(self):
        return dict(self.data)

    def render(self):
        return json.dumps(self.data)

    def fingerprint(self):
        return json.dumps(self.data, sort_keys=True)


SCHEMA = FakeSchema({"name": "create_event", "description": "Creates an event.", "note": "Does not send invites."})


class FakeAtomizer(Atomizer):
    def __init__(self):
        self.calls = 0

    def atomize(self, schema):
        self.calls += 1
        return [Atom((k,), k) for k in schema.to_dict() if k != "name"]

    def delete(self, schema, atoms):
        gone = {a.path[0] for a in atoms}
        return FakeSchema({k: v for k, v in schema.to_dict().items() if k not in gone})


class ByKind(Compressor):
    def select(self, atoms, caller):
        return [a for a in atoms if a.kind in self.kinds]


class FakeCaller(ToolCaller):
    """Sends invites unless the schema says it cannot."""
    def __init__(self, name, reconstructions=None):
        self.name, self.schemas = name, []
        self.reconstructions = reconstructions or {}
        self.regeneration_calls = []

    def call(self, schema, query):
        self.schemas.append(schema)
        return {"name": schema.name, "arguments": {"title": query, "invite": "note" not in schema.to_dict()}}

    def regenerate(self, compressed, atom):
        self.regeneration_calls.append(atom)
        return self.reconstructions.get(atom.path)


class SameCall(Judge):
    def score(self, original, compressed):
        return float(original == compressed)


def make(kinds):
    atomizer = FakeAtomizer()
    return Pipeline(atomizer, ByKind(kinds), SchemaJudge(), InMemoryCache()), atomizer


class PipelineTest(unittest.TestCase):
    def test_bases_are_abstract(self):
        for base in (Schema, Atomizer, Compressor, ToolCaller, Judge, SchemaCache):
            with self.assertRaises(TypeError):
                base() if base is not Compressor else base(set())

    def test_single_sentence_ablation_removes_only_that_sentence(self):
        schema = ToolSchema({"name": "demo", "description": "First sentence. Second sentence."})
        atomizer = ToolSchemaAtomizer()
        atoms = atomizer.atomize(schema)
        ablated = atomizer.delete(schema, [atoms[0]])
        self.assertEqual(ablated.to_dict()["description"], "Second sentence.")

    def test_scores_atoms_once_then_rethresholds_for_each_tau(self):
        pipe, _ = make({"description", "note"})
        caller = FakeCaller("model-a", {
            ("description",): "Creates an event.",
            ("note",): "Does not send invites",  # punctuation difference receives no exact text credit
        })
        results = pipe.run_pipeline(SCHEMA, caller, [0.8, 0.0])
        self.assertEqual(len(caller.regeneration_calls), 2)
        self.assertEqual(len(results[0.8].atom_scores), 2)
        self.assertEqual(results[0.8].schema.to_dict(), {
            "name": "create_event", "note": "Does not send invites."
        })
        self.assertEqual(results[0.0].schema.to_dict(), {"name": "create_event"})
        pipe.run_pipeline(SCHEMA, caller, [0.5])
        self.assertEqual(len(caller.regeneration_calls), 2)


@TODO
class ToolSchemaTest(unittest.TestCase):
    def test_fingerprint_is_content_based(self):
        """Equal content gives equal fingerprints regardless of key order; any edit changes it."""


@TODO
class ToolSchemaAtomizerTest(unittest.TestCase):
    def test_contract_is_protected(self):
        """Name, property keys, type and required never become atoms."""

    def test_atoms_do_not_overlap(self):
        """Every deletable span belongs to exactly one atom."""


@TODO
class LLMToolCallerTest(unittest.TestCase):
    def test_parses_tool_call(self):
        """Returns {"name", "arguments"} for well-formed output, and a sentinel for unparsable output."""


@TODO
class JudgeTest(unittest.TestCase):
    def test_scores_in_unit_interval(self):
        """Exact and argument judges return scores in [0, 1]; identical calls score 1."""


if __name__ == "__main__":
    unittest.main()
