"""Which atoms are deleted at a tau: the coarsest passing atoms, sparing the weakest child when all children pass."""
import unittest

from examples.demo_pipeline import run
from vgc import Atom, children_of, deletions_at, spare_weakest_child

P = Atom(("p",), "enum")
K = [Atom(("p", i), "enum_value", 1, ("p",)) for i in range(3)]


def scores(parent, *kids):
    return {P: parent, **dict(zip(K, kids))}


class SpareWeakestChildTest(unittest.TestCase):
    def test_all_children_pass_and_the_parent_fails_so_the_weakest_child_stays(self):
        table = scores(0.4, 0.9, 0.8, 0.95)
        self.assertEqual(deletions_at(table, 0.7), [K[0], K[2]])  # K[1] scores lowest and stays

    def test_ties_go_to_the_first_child(self):
        self.assertEqual(deletions_at(scores(0.4, 0.9, 0.9, 0.9), 0.7), [K[1], K[2]])

    def test_a_passing_parent_replaces_its_children_and_nothing_is_spared(self):
        self.assertEqual(deletions_at(scores(0.9, 0.9, 0.8, 0.95), 0.7), [P])

    def test_a_failing_child_means_nothing_is_spared(self):
        self.assertEqual(deletions_at(scores(0.4, 0.9, 0.5, 0.95), 0.7), [K[0], K[2]])

    def test_an_only_child_is_kept_when_its_parent_fails(self):
        only = Atom(("q", 0), "default", 1, ("q",))
        parent = Atom(("q",), "optional_property")
        self.assertEqual(deletions_at({parent: 0.3, only: 0.95}, 0.7), [])

    def test_children_outside_the_eligible_set_are_not_selected(self):
        self.assertEqual(deletions_at(scores(0.4, 0.9, 0.8, 0.95), 0.7, eligible=[K[0], K[1]]), [K[0], K[1]])

    def test_nested_parents_are_each_guarded(self):
        grand = Atom(("g",), "optional_property")
        mid = Atom(("g", "m"), "enum", 1, ("g",))
        leaves = [Atom(("g", "m", i), "enum_value", 2, ("g", "m")) for i in range(2)]
        table = {grand: 0.2, mid: 0.3, leaves[0]: 0.9, leaves[1]: 0.8}
        self.assertEqual(deletions_at(table, 0.7), [leaves[0]])  # the weaker leaf stays; mid is not all-selected, so grand is untouched

    def test_spare_weakest_child_on_its_own(self):
        table = scores(0.4, 0.9, 0.8, 0.95)
        self.assertEqual(spare_weakest_child(K, list(table), table), [K[0], K[2]])
        self.assertEqual(spare_weakest_child([K[0], K[1]], list(table), table), [K[0], K[1]])  # not all children selected


class ToyPipelineSelectionTest(unittest.TestCase):
    def test_the_enum_survives_when_its_values_pass_but_it_does_not(self):
        """At tau=0.95 the values score 1.0 and the enum 0.92: one value stays, so the enum is not emptied."""
        out, scores_ = run([0.95])
        chosen = {a.path for a in out[0.95][0]}
        enum = ("parameters", "properties", "visibility", "enum")
        self.assertNotIn(enum, chosen)
        self.assertEqual(len([p for p in chosen if p[:4] == enum and len(p) == 5]), 2)  # two of the three values
        self.assertEqual(out[0.95][1].to_dict()["parameters"]["properties"]["visibility"]["enum"], ["default"])

    def test_no_unselected_parent_ever_loses_all_its_children(self):
        scores_ = run([1.0])[1]
        atoms = list(scores_)
        for tau in (1.0, 0.95, 0.92, 0.9, 0.88, 0.8, 0.5, 0.3, 0.0):
            chosen = set(deletions_at(scores_, tau))
            for parent in atoms:
                kids = children_of(atoms, parent)
                if kids and parent not in chosen:
                    self.assertFalse(all(k in chosen for k in kids), (tau, parent.path))

    def test_deletions_never_include_an_atom_inside_another_deleted_atom(self):
        scores_ = run([1.0])[1]
        for tau in (1.0, 0.8, 0.0):
            paths = [a.path for a in deletions_at(scores_, tau)]
            for path in paths:
                self.assertFalse(any(len(path) > len(o) and path[:len(o)] == o for o in paths), (tau, path))


if __name__ == "__main__":
    unittest.main()
