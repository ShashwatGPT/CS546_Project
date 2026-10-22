"""The closed-book prompt and the parser for the model's reply."""
import unittest

from examples.demo_pipeline import TOOL
from vgc import ToolSchema, ToolSchemaAtomizer, closed_book_prompt, parse_regeneration
from vgc.prompts import KINDS, location

SCHEMA = ToolSchema(TOOL)
ATOMIZER = ToolSchemaAtomizer()
ATOMS = ATOMIZER.atomize(SCHEMA)
BY_PATH = {a.path: a for a in ATOMS}
VIS = ("parameters", "properties", "visibility")


def prompt_for(atom, atomizer=ATOMIZER):
    return closed_book_prompt(atomizer.mask(SCHEMA, [atom]), atom, atomizer.marker(atom))


class PromptTest(unittest.TestCase):
    def test_every_atom_kind_has_a_prompt(self):
        kinds = {a.kind for a in ATOMS}
        self.assertTrue(kinds <= set(KINDS))
        for atom in ATOMS:
            self.assertIn(ATOMIZER.marker(atom), prompt_for(atom))

    def test_prompt_shows_the_masked_schema_the_location_and_the_closed_book_rule(self):
        atom = BY_PATH[VIS + ("enum", 1)]
        text = prompt_for(atom)
        self.assertIn('"[MASK:enum_value]"', text)  # the marker sits in the schema JSON
        self.assertIn("`parameters.properties.visibility.enum[1]`", text)
        self.assertIn("cannot call tools", text)
        schema_section = text.split("Tool definition (JSON):")[1].split("Rebuild the piece")[0]
        self.assertNotIn('"public"', schema_section)  # the answer is masked out of the enum

    def test_reply_format_matches_the_kind(self):
        self.assertIn("plain text", prompt_for(BY_PATH[("description", 1)]))
        self.assertIn("JSON list", prompt_for(BY_PATH[VIS + ("enum",)]))
        self.assertIn("single JSON value", prompt_for(BY_PATH[VIS + ("default",)]))
        self.assertIn("JSON object", prompt_for(BY_PATH[VIS]))

    def test_head_words_are_part_of_the_piece(self):
        text = prompt_for(BY_PATH[VIS + ("description",)])
        self.assertIn("Visibility [MASK:param_description]", text)
        self.assertIn("including those words", text)

    def test_plain_marker_when_kind_is_off(self):
        plain = ToolSchemaAtomizer(mask_with_kind=False)
        atom = BY_PATH[VIS + ("enum", 1)]
        text = closed_book_prompt(plain.mask(SCHEMA, [atom]), atom, plain.marker(atom))
        self.assertIn("[MASK]", text)
        self.assertNotIn("[MASK:", text)

    def test_marker_defaults_to_the_config(self):
        atom = BY_PATH[VIS + ("default",)]
        self.assertEqual(closed_book_prompt(ATOMIZER.mask(SCHEMA, [atom]), atom), prompt_for(atom))

    def test_location_is_readable(self):
        self.assertEqual(location(BY_PATH[("description", 1)]), "`description` (sentence 2)")
        self.assertEqual(location(BY_PATH[VIS + ("enum", 1)]), "`parameters.properties.visibility.enum[1]`")
        self.assertEqual(location(BY_PATH[VIS + ("description", 0)]), "`parameters.properties.visibility.description` (sentence 1)")

    def test_joint_masks_are_told_apart_by_location(self):
        atoms = [BY_PATH[VIS + ("enum", 0)], BY_PATH[VIS + ("enum", 1)]]
        masked = ATOMIZER.mask(SCHEMA, atoms)
        first, second = (closed_book_prompt(masked, a, ATOMIZER.marker(a)) for a in atoms)
        self.assertIn("enum[0]", first)
        self.assertIn("enum[1]", second)
        self.assertIn("Ignore any other marker", first)


class ParseTest(unittest.TestCase):
    def test_text_is_stripped_of_quotes_and_fences(self):
        atom = BY_PATH[("description", 1)]
        self.assertEqual(parse_regeneration('  "Does not send invites."  ', atom), "Does not send invites.")
        self.assertEqual(parse_regeneration("```\nDoes not send invites.\n```", atom), "Does not send invites.")
        self.assertEqual(parse_regeneration("Does not send invites.", atom), "Does not send invites.")

    def test_json_kinds_are_decoded(self):
        self.assertEqual(parse_regeneration('["default", "public"]', BY_PATH[VIS + ("enum",)]), ["default", "public"])
        self.assertEqual(parse_regeneration('```json\n"public"\n```', BY_PATH[VIS + ("enum", 1)]), "public")
        self.assertEqual(parse_regeneration("true", BY_PATH[VIS + ("default",)]), True)
        self.assertEqual(parse_regeneration('{"description": "d"}', BY_PATH[VIS]), {"description": "d"})

    def test_undecodable_json_comes_back_as_text(self):
        self.assertEqual(parse_regeneration("public or private", BY_PATH[VIS + ("enum",)]), "public or private")


if __name__ == "__main__":
    unittest.main()
