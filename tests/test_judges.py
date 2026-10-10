import unittest

from vgc import (Atom, CoverageJudge, ExactJudge, FidelityJudge, SemanticJudge,
                 ToolSchema, ToolSchemaAtomizer, atom_value)


class ExactAndCoverageTest(unittest.TestCase):
    def setUp(self):
        self.schema = ToolSchema({"name": "demo", "description": "Creates events. Does not send invites.",
                                  "parameters": {"type": "object", "properties": {
                                      "visibility": {"type": "string", "description": "Who can see it.",
                                                     "enum": ["public", "private"], "default": "private"}}}})
        self.atoms = ToolSchemaAtomizer().atomize(self.schema)

    def atom(self, kind):
        return next(a for a in self.atoms if a.kind == kind)

    def test_sentence_truth_uses_span(self):
        sentence = next(a for a in self.atoms if a.kind == "description_sentence" and a.path[-1] == 1)
        self.assertEqual(atom_value(self.schema, sentence), "Does not send invites.")
        self.assertEqual(ExactJudge().score_atom(self.schema, "Does not send invites.", sentence), 1)

    def test_enums_are_order_independent_but_not_partial(self):
        judge, atom = ExactJudge(), self.atom("enum")
        self.assertEqual(judge.score_atom(self.schema, ["private", "public"], atom), 1)
        for invalid in (["private"], ["public", "private", "secret"], "public"):
            self.assertEqual(judge.score_atom(self.schema, invalid, atom), 0)

    def test_bool_is_not_a_number_and_nested_literals_are_supported(self):
        atom = Atom(("default",), "default")
        judge = ExactJudge()
        self.assertEqual(judge.score_atom(ToolSchema({"name": "x", "default": 1}), True, atom), 0)
        self.assertEqual(judge.score_atom(ToolSchema({"name": "x", "default": 1}), 1.0, atom), 1)
        schema = ToolSchema({"name": "x", "enum": [{"a": [1]}, None]})
        self.assertEqual(judge.score_atom(schema, [None, {"a": [1]}], Atom(("enum",), "enum")), 1)

    def test_property_score_checks_values_ignores_visible_type_and_penalizes_extras(self):
        judge, atom = CoverageJudge(), self.atom("optional_property")
        truth = atom_value(self.schema, atom)
        content = {k: v for k, v in truth.items() if k != "type"}
        self.assertEqual(judge.score_atom(self.schema, content, atom), 1)
        self.assertEqual(judge.score_atom(self.schema, {"type": "string"}, atom), 0)
        self.assertEqual(judge.score_atom(self.schema, {"default": "public"}, atom), 0)
        self.assertAlmostEqual(judge.score_atom(self.schema, {"default": "private"}, atom), 1 / 3)
        self.assertEqual(judge.score_atom(self.schema, {**content, "extra": "invented"}, atom), 0.75)
        self.assertEqual(judge.score_atom(self.schema, {**content, "type": "number"}, atom), 0)


class SemanticTest(unittest.TestCase):
    def setUp(self):
        self.schema = ToolSchema({"name": "demo", "description": "Creates events. Does not send invites."})
        self.atom = ToolSchemaAtomizer().atomize(self.schema)[0]

    def test_judge_receives_reference_candidate_and_claim_rubric(self):
        prompts = []
        def complete(prompt):
            prompts.append(prompt)
            return '{"score": 0.25, "reason": "Candidate reverses the invite side effect."}'
        judge = SemanticJudge(complete)
        self.assertEqual(judge.score_atom(self.schema, "Creates events and sends invites.", self.atom), 0.25)
        self.assertIn("Does not send invites.", prompts[0])
        self.assertIn("negation", prompts[0])
        self.assertIn("unsupported", prompts[0])
        self.assertEqual(judge.evaluations[0]["score"], 0.25)

    def test_exact_match_and_wrong_types_do_not_need_a_model(self):
        def forbidden(prompt):
            self.fail("Unexpected judge call")
        judge = SemanticJudge(forbidden)
        self.assertEqual(judge.score_atom(self.schema, self.schema.to_dict()["description"], self.atom), 1)
        self.assertEqual(judge.score_atom(self.schema, {}, self.atom), 0)

    def test_malformed_nonfinite_and_out_of_range_scores_fail_loudly(self):
        replies = ["not json", "[]", '{"score": NaN, "reason": "x"}',
                   '{"score": 0.5}', '{"score": true, "reason": "x"}',
                   '{"score": 1.1, "reason": "x"}', '{"score": "0.5", "reason": "x"}']
        for reply in replies:
            with self.subTest(reply=reply), self.assertRaises(ValueError):
                SemanticJudge(lambda _: reply).score_atom(self.schema, "Different text", self.atom)

    def test_fidelity_dispatches_structured_atoms_without_semantic_calls(self):
        def forbidden(prompt):
            self.fail("Unexpected semantic request")
        judge = FidelityJudge(SemanticJudge(forbidden))
        schema = ToolSchema({"name": "x", "parameters": {"default": False}})
        atom = ToolSchemaAtomizer().atomize(schema)[0]
        self.assertEqual(judge.score_atom(schema, False, atom), 1)
        self.assertEqual(judge.score_atom(schema, 0, atom), 0)


if __name__ == "__main__":
    unittest.main()
