"""The end-to-end demo doubles as an integration test: real Pipeline, ToolSchemaAtomizer, toy model and judge."""
import unittest

from examples.demo_pipeline import TOOL, run
from vgc import ToolSchema, ToolSchemaAtomizer
from vgc.core import is_within

SCHEMA = ToolSchema(TOOL)
ATOMS = ToolSchemaAtomizer().atomize(SCHEMA)
INVITES = ATOMS[2]       # "Does not send invites."  the model cannot guess a side effect
VIS_DESC = ATOMS[6]      # visibility description    recoverable from the enum and default
VIS_ENUM = ATOMS[9]      # visibility enum           recoverable from the description


def kinds_paths(atoms):
    return {a.path for a in atoms}


class DemoPipelineTest(unittest.TestCase):
    def test_scores_reflect_what_the_model_can_recover(self):
        _, scores = run([1.0])
        self.assertEqual(scores[INVITES], 0.0)
        self.assertEqual(scores[ATOMS[1]], 1.0)          # rebuilt from the tool name
        self.assertEqual(scores[ATOMS[5]], 0.25)         # optional property: nothing left to rebuild it from
        self.assertTrue(all(0 <= s <= 1 for s in scores.values()))

    def test_strict_tau_deletes_only_recoverable_atoms(self):
        out, scores = run([1.0])
        chosen, compressed = out[1.0]
        self.assertTrue(all(scores[a] == 1.0 for a in chosen))
        self.assertEqual(compressed.to_dict()["description"], "Does not send invites. Returns the event id.")  # a1 gone, wholly
        self.assertLess(len(compressed.render()), len(SCHEMA.render()))

    def test_joint_beam_blocks_deleting_both_sides_of_a_dependency(self):
        """The description and the enum each pass alone, but each is recoverable only from the other."""
        out, scores = run([0.9], use_beam=True)
        chosen, _ = out[0.9]
        self.assertGreaterEqual(scores[VIS_DESC], 0.9)
        self.assertGreaterEqual(scores[VIS_ENUM], 0.9)
        self.assertFalse({VIS_DESC.path, VIS_ENUM.path} <= kinds_paths(chosen))

    def test_independent_rule_deletes_both_sides_of_a_dependency(self):
        """What the joint check guards against; the independent rule leaves it to the accuracy curve."""
        chosen = run([0.9])[0][0.9][0]
        self.assertTrue({VIS_DESC.path, VIS_ENUM.path} <= kinds_paths(chosen))

    def test_slow_sweep_deletes_one_side_before_the_other(self):
        """The description scores 1.0 and the enum 0.92, so a sweep that steps slowly from 1.0 takes them one at a time."""
        out, scores = run([0.95, 0.9])
        self.assertIn(VIS_DESC.path, kinds_paths(out[0.95][0]))
        self.assertNotIn(VIS_ENUM.path, kinds_paths(out[0.95][0]))
        self.assertTrue({VIS_DESC.path, VIS_ENUM.path} <= kinds_paths(out[0.9][0]))

    @unittest.expectedFailure
    def test_deleting_every_value_of_an_enum_requires_the_enum_itself_to_pass(self):
        """Known issue: the values each pass at tau=0.95, but deleting all of them deletes the enum, which scores 0.92."""
        compressed = run([0.95])[0][0.95][1].to_dict()
        self.assertIn("enum", compressed["parameters"]["properties"]["visibility"])

    def test_lower_tau_never_keeps_more(self):
        taus = [1.0, 0.9, 0.7, 0.4, 0.0]
        out, _ = run(taus)
        sizes = [len(out[t][1].render()) for t in taus]
        self.assertEqual(sizes, sorted(sizes, reverse=True))

    def test_tau_zero_deletes_everything_but_the_contract(self):
        out, _ = run([0.0])
        self.assertEqual(out[0.0][1].to_dict(), {
            "name": "create_event",
            "parameters": {"type": "object", "required": ["title"],
                           "properties": {"title": {"type": "string"}, "visibility": {"type": "string"}}},
        })  # nothing of a deleted atom stays, not even a head; the optional property keeps its key and type

    def test_chosen_set_has_no_atom_covered_by_a_chosen_ancestor(self):
        """Every atom is scored, but a parent that passes replaces its children: at tau=1.0 a6 is chosen, not a6, a7, a8."""
        for tau in (1.0, 0.7, 0.4, 0.0):
            chosen = run([tau])[0][tau][0]
            paths = [a.path for a in chosen]
            for path in paths:
                self.assertFalse(any(is_within(path, other) for other in paths), (tau, path))
        chosen = run([1.0])[0][1.0][0]
        self.assertIn(VIS_DESC.path, kinds_paths(chosen))
        self.assertTrue(all(a.path[:len(VIS_DESC.path)] != VIS_DESC.path or a == VIS_DESC for a in chosen))

    def test_beam_prefers_the_deletion_that_saves_more_not_the_one_with_more_atoms(self):
        """At tau=0.85 {description} saves more than {enum, default}, which has more atoms but depends on the description."""
        out, _ = run([0.85], use_beam=True)
        saved = len(SCHEMA.render()) - len(out[0.85][1].render())
        alternative = ToolSchemaAtomizer().delete(SCHEMA, [ATOMS[1], ATOMS[3], ATOMS[4], ATOMS[9], ATOMS[13]])
        self.assertGreaterEqual(saved, len(SCHEMA.render()) - len(alternative.render()))

    def test_wider_beam_does_not_save_fewer_characters(self):
        sizes = [len(run([0.85], beam_width=w, use_beam=True)[0][0.85][1].render()) for w in (1, 4, 64)]
        self.assertEqual(sizes, sorted(sizes, reverse=True))

    def test_all_atoms_are_scored_even_when_a_parent_passes(self):
        """Scoring is independent of the tau gate, so a sweep never needs another model call."""
        _, scores = run([1.0])
        self.assertEqual(len(scores), len(ATOMS))

    def test_a_failing_parent_leaves_its_passing_children_as_the_finer_cut(self):
        """The whole description scores 0.53, below tau=0.7, while two of its sentences pass: only those are deleted."""
        out, scores = run([0.7])
        chosen = out[0.7][0]
        self.assertLess(scores[ATOMS[0]], 0.7)
        self.assertNotIn(ATOMS[0].path, kinds_paths(chosen))
        self.assertTrue({ATOMS[1].path, ATOMS[3].path} <= kinds_paths(chosen))
        self.assertNotIn(ATOMS[2].path, kinds_paths(chosen))


if __name__ == "__main__":
    unittest.main()
