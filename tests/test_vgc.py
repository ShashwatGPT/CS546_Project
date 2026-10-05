"""Checks for the abstract components and reusable pipeline orchestration."""
import json
import unittest

from vgc import Atom, Atomizer, Compressor, Judge, Pipeline, Schema, SchemaCache, ToolCaller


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


class FakeAtomizer(Atomizer):
    def atomize(self, schema):
        return [Atom((key,), key) for key in schema.to_dict() if key != "name"]

    def delete(self, schema, atoms):
        removed = {atom.path[0] for atom in atoms}
        return FakeSchema({key: value for key, value in schema.to_dict().items() if key not in removed})


class FakeCompressor(Compressor):
    def select(self, atoms, caller):
        return atoms


class FakeCaller(ToolCaller):
    def __init__(self):
        self.regeneration_calls = []

    @property
    def name(self):
        return "fake-model"

    def call(self, schema, query):
        return {}

    def regenerate_closed_book(self, compressed, atom):
        self.regeneration_calls.append(atom)
        remaining = compressed.to_dict()
        if atom.kind == "description":
            return "safe" if "note" in remaining else "wrong"
        return "right" if "description" in remaining else "wrong"


class FakeJudge(Judge):
    def score_atom(self, original, regenerated, atom):
        expected_regeneration = {"description": "safe", "note": "right"}[atom.kind]
        return float(regenerated == expected_regeneration)


class FakeCache(SchemaCache):
    def __init__(self):
        self.values = {}

    def get(self, model, schema):
        return self.values.get((model, schema.fingerprint()))

    def put(self, model, schema, compressed):
        self.values[(model, schema.fingerprint())] = compressed


class AbstractInterfaceTest(unittest.TestCase):
    def test_interfaces_cannot_be_instantiated(self):
        for interface in (Schema, Atomizer, Compressor, ToolCaller, Judge, SchemaCache):
            with self.subTest(interface=interface.__name__), self.assertRaises(TypeError):
                interface()

    def test_mask_defaults_to_delete_for_atomizers_without_a_marker(self):
        schema = FakeSchema({"name": "demo", "description": "description text", "note": "important note"})
        atomizer = FakeAtomizer()
        atoms = atomizer.atomize(schema)
        self.assertEqual(atomizer.mask(schema, atoms).to_dict(), atomizer.delete(schema, atoms).to_dict())

    def test_pipeline_scores_atoms_on_the_masked_schema(self):
        masked = []

        class MaskingAtomizer(FakeAtomizer):
            def mask(self, schema, atoms):
                masked.append([atom.path for atom in atoms])
                return super().mask(schema, atoms)

        pipeline = Pipeline(MaskingAtomizer(), FakeCompressor(), FakeJudge(), FakeCache())
        pipeline.run_pipeline(FakeSchema({"name": "demo", "description": "d", "note": "n"}), FakeCaller(), [0.5], max_workers=1)
        self.assertEqual(masked[:2], [[("description",)], [("note",)]])  # one atom at a time, while scoring

    def test_independent_rule_is_the_default_and_deletes_every_passing_atom(self):
        pipeline = Pipeline(FakeAtomizer(), FakeCompressor(), FakeJudge(), FakeCache())
        caller = FakeCaller()
        schema = FakeSchema({"name": "demo", "description": "description text", "note": "important note"})

        results = pipeline.run_pipeline(schema, caller, [0.8])

        self.assertFalse(pipeline.use_beam)
        self.assertEqual(results[0.8].schema.to_dict(), {"name": "demo"})  # each passes alone, so both go
        self.assertEqual(len(caller.regeneration_calls), 2)  # one per atom, no joint re-checks

    def test_joint_beam_is_opt_in_and_keeps_one_of_two_dependent_atoms(self):
        pipeline = Pipeline(FakeAtomizer(), FakeCompressor(), FakeJudge(), FakeCache(), use_beam=True)
        caller = FakeCaller()
        schema = FakeSchema({"name": "demo", "description": "description text", "note": "important note"})

        results = pipeline.run_pipeline(schema, caller, [0.8, 0.0])

        self.assertEqual(len(results[0.8].schema.to_dict()), 2)
        self.assertEqual(results[0.0].schema.to_dict(), {"name": "demo"})
        self.assertEqual(len(caller.regeneration_calls), 4)
        pipeline.run_pipeline(schema, caller, [0.5])
        self.assertEqual(len(caller.regeneration_calls), 4)

    def test_pipeline_runs_a_threshold_sweep_using_shared_scores(self):
        pipeline = Pipeline(FakeAtomizer(), FakeCompressor(), FakeJudge(), FakeCache(), use_beam=True)
        caller = FakeCaller()
        schema = FakeSchema({
            "name": "demo",
            "description": "description text",
            "note": "important note",
        })

        results = pipeline.run_pipeline(schema, caller, [0.8, 0.0])

        self.assertEqual(len(results[0.8].schema.to_dict()), 2)
        self.assertEqual(results[0.0].schema.to_dict(), {"name": "demo"})
        self.assertEqual(len(caller.regeneration_calls), 4)
        pipeline.run_pipeline(schema, caller, [0.5])
        self.assertEqual(len(caller.regeneration_calls), 4)


if __name__ == "__main__":
    unittest.main()
