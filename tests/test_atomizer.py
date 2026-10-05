"""Atomization of function-calling tool schemas: the BFCL and RoTBench shapes, and a MetaTool description wrapped as name plus description.

Run: py -m unittest discover -s tests -t .
"""
import copy
import unittest

from vgc import ToolSchema, ToolSchemaAtomizer, children_of, roots, split_sentences
from vgc.core import is_within

# MetaTool ships natural-language descriptions only; we wrap one as name plus description.
METATOOL = {"name": "calculator", "description": "A calculator app that executes a given formula. It can run basic and advanced operations."}

# BFCL: "dict" parameters, one optional parameter with a default.
BFCL = {
    "name": "github_star",
    "description": "Generates a URL for tracking star history.",
    "parameters": {
        "type": "dict",
        "required": ["repos"],
        "properties": {
            "repos": {"type": "string", "description": "A comma-separated list of repositories, such as 'octocat/Hello-World'."},
            "aligned": {"type": "boolean", "description": "Whether to align the timelines. If true, all start together.", "default": False},
        },
    },
}

# RoTBench / Figure 1: object parameters, an enum, an array of objects.
ROTBENCH = {
    "name": "create_event",
    "description": "Creates a new event. Does not send invites. Returns the event id.",
    "parameters": {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "Event title."},
            "visibility": {"type": "string", "enum": ["default", "public", "private"],
                           "description": "Visibility is default, public, or private. Defaults to default."},
            "guests": {"type": "array", "items": {"type": "object", "required": ["email"], "properties": {
                "email": {"type": "string", "description": "Guest email. Must be valid."},
                "role": {"type": "string", "enum": ["viewer"]}}}},
        },
        "required": ["title"],
    },
}


def paths(atoms, kind):
    return [a.path for a in atoms if a.kind == kind]


def skeleton(data):
    """The call contract: name, every property key with its type, and required lists; all free content removed.

    Below a required property the structure is contract too; below an optional property it is content."""
    def node(n):
        out = {"type": n.get("type")}
        if "required" in n:
            out["required"] = n["required"]
        required = set(n.get("required", []))
        if "properties" in n:
            out["properties"] = {k: node(v) if k in required else {"type": v.get("type")} for k, v in n["properties"].items()}
        if isinstance(n.get("items"), dict):
            out["items"] = node(n["items"])
        return out
    return {"name": data["name"], "parameters": node(data["parameters"])} if "parameters" in data else {"name": data["name"]}


class ToolSchemaTest(unittest.TestCase):
    def test_name_dict_render(self):
        schema = ToolSchema(BFCL)
        self.assertEqual(schema.name, "github_star")
        self.assertEqual(schema.to_dict(), BFCL)
        self.assertIn("github_star", schema.render())

    def test_to_dict_is_a_copy(self):
        schema = ToolSchema(copy.deepcopy(BFCL))
        schema.to_dict()["parameters"]["required"].append("x")
        self.assertEqual(schema.to_dict(), BFCL)

    def test_fingerprint_is_content_based(self):
        a = ToolSchema({"name": "t", "description": "d", "parameters": {"type": "object"}})
        b = ToolSchema({"parameters": {"type": "object"}, "description": "d", "name": "t"})
        c = ToolSchema({"name": "t", "description": "d!", "parameters": {"type": "object"}})
        self.assertEqual(a.fingerprint(), b.fingerprint())
        self.assertNotEqual(a.fingerprint(), c.fingerprint())

    def test_requires_a_name(self):
        with self.assertRaises(ValueError):
            ToolSchema({"description": "no name"})


class SplitSentencesTest(unittest.TestCase):
    def test_segments_tile_the_text(self):
        for text in ["One. Two!  Three?", "  Lead. Tail.  ", "Single sentence", "Ends with e.g. this one. Next.", "Pi is 3.14. See U.S. law. Fine."]:
            segments = split_sentences(text)
            self.assertEqual("".join(text[s:e] for s, e in segments), text)
            self.assertEqual(segments[0][0], 0)
            self.assertTrue(all(a[1] == b[0] for a, b in zip(segments, segments[1:])))

    def test_guards(self):
        self.assertEqual(len(split_sentences("Use e.g. a name. Done.")), 2)
        self.assertEqual(len(split_sentences("Costs 3.5 dollars. Cheap.")), 2)
        self.assertEqual(len(split_sentences("Made in the U.S. by hand. Cheap.")), 2)
        self.assertEqual(len(split_sentences("One. two lowercase continues.")), 1)
        self.assertEqual(len(split_sentences("Rank of the card (e.g. Ace, 2, King). Default is 1.")), 2)  # no cut after "(e.g."
        self.assertEqual(split_sentences(""), [])


class ToolSchemaAtomizerTest(unittest.TestCase):
    atomizer = ToolSchemaAtomizer()
    quarter = ToolSchemaAtomizer(keep_fraction=0.25)

    def atomize(self, data):
        return self.atomizer.atomize(ToolSchema(data))

    def test_metatool_has_only_the_description_tree(self):
        atoms = self.atomize(METATOOL)
        self.assertEqual([(a.kind, a.level) for a in atoms],
                         [("description", 0), ("description_sentence", 1), ("description_sentence", 1)])

    def test_every_component_has_a_coarse_atom_and_finer_children(self):
        atoms = self.atomize(ROTBENCH)
        whole = next(a for a in atoms if a.path == ("description",))
        kids = children_of(atoms, whole)
        self.assertEqual([k.kind for k in kids], ["description_sentence"] * 3)
        self.assertTrue(all(k.level == whole.level + 1 for k in kids))
        enum = next(a for a in atoms if a.path == ("parameters", "properties", "visibility", "enum"))
        self.assertEqual([k.kind for k in children_of(atoms, enum)], ["enum_value"] * 3)

    def test_single_part_components_have_no_duplicate_child(self):
        atoms = self.atomize(ROTBENCH)
        self.assertEqual(paths(atoms, "param_description_sentence").count(("parameters", "properties", "title", "description", 0)), 0)
        enum = next(a for a in atoms if a.path[-3:] == ("role", "enum") or a.path[-2:] == ("role", "enum"))
        self.assertEqual(children_of(atoms, enum), [])

    def test_optional_properties_wrap_their_content_required_ones_do_not(self):
        atoms = self.atomize(ROTBENCH)
        optional = {a.path[-1] for a in atoms if a.kind == "optional_property"}
        self.assertEqual(optional, {"visibility", "guests", "role"})  # not title, not email
        email = next(a for a in atoms if a.path == ("parameters", "properties", "guests", "items", "properties", "email", "description"))
        self.assertEqual(email.parent, ("parameters", "properties", "guests"))
        title = next(a for a in atoms if a.path == ("parameters", "properties", "title", "description"))
        self.assertIsNone(title.parent)
        self.assertEqual(title.level, 0)

    def test_bfcl_default_is_an_atom(self):
        atoms = self.atomize(BFCL)
        self.assertEqual(paths(atoms, "default"), [("parameters", "properties", "aligned", "default")])
        self.assertEqual(paths(atoms, "optional_property"), [("parameters", "properties", "aligned")])

    def test_contract_is_protected(self):
        """Name, property keys, type and required are never atoms, and survive deleting everything."""
        for data in (METATOOL, BFCL, ROTBENCH):
            schema = ToolSchema(data)
            atoms = self.atomizer.atomize(schema)
            for a in atoms:
                self.assertNotIn(a.path[-1], ("name", "type", "required"))
                self.assertNotEqual(a.path, ("parameters",))
            gutted = self.atomizer.delete(schema, atoms)
            self.assertEqual(skeleton(gutted.to_dict()), skeleton(data))
            self.assertEqual(gutted.name, data["name"])

    def test_atoms_do_not_overlap(self):
        """Any two atoms are disjoint, or one contains the other; parent links say which."""
        for data in (METATOOL, BFCL, ROTBENCH):
            atoms = self.atomize(data)
            by_path = {a.path: a for a in atoms}
            self.assertEqual(len(by_path), len(atoms))  # unique addresses
            for a in atoms:
                if a.parent is None:
                    self.assertEqual(a.level, 0)
                else:
                    self.assertEqual(a.level, by_path[a.parent].level + 1)
            for a in atoms:  # siblings never nest
                for b in atoms:
                    if a is not b and a.parent == b.parent:
                        self.assertFalse(is_within(a.path, b.path) or is_within(b.path, a.path))
            # sentence atoms of one text tile it exactly
            for whole in atoms:
                kids = [k for k in children_of(atoms, whole) if k.span]
                if kids:
                    text = ToolSchema(data).to_dict()
                    for step in whole.path:
                        text = text[step]
                    self.assertEqual("".join(text[k.span[0]:k.span[1]] for k in kids), text)

    def test_delete_does_not_mutate_the_original(self):
        schema = ToolSchema(copy.deepcopy(ROTBENCH))
        self.atomizer.delete(schema, self.atomizer.atomize(schema))
        self.assertEqual(schema.to_dict(), ROTBENCH)

    def test_delete_nothing_is_identity(self):
        schema = ToolSchema(ROTBENCH)
        self.assertEqual(self.atomizer.delete(schema, []).to_dict(), ROTBENCH)

    def test_delete_whole_description_removes_it_entirely(self):
        atoms = self.atomize(ROTBENCH)
        whole = next(a for a in atoms if a.path == ("description",))
        out = self.quarter.delete(ToolSchema(ROTBENCH), [whole]).to_dict()
        self.assertNotIn("description", out)  # nothing of the head stays
        self.assertEqual(out["parameters"], ROTBENCH["parameters"])

    def test_delete_one_sentence_removes_it_entirely_and_leaves_the_rest_intact(self):
        atoms = self.atomize(ROTBENCH)
        sentences = [a for a in atoms if a.kind == "description_sentence"]
        text = lambda i: self.quarter.delete(ToolSchema(ROTBENCH), [sentences[i]]).to_dict()["description"]
        self.assertEqual(text(1), "Creates a new event. Returns the event id.")
        self.assertEqual(text(2), "Creates a new event. Does not send invites.")  # no dangling space
        self.assertEqual(text(0), "Does not send invites. Returns the event id.")

    def test_deleting_every_sentence_drops_the_key(self):
        sentences = [a for a in self.atomize(METATOOL) if a.kind == "description_sentence"]
        self.assertNotIn("description", self.quarter.delete(ToolSchema(METATOOL), sentences).to_dict())

    def test_delete_never_leaves_a_marker_or_a_head(self):
        for data in (METATOOL, BFCL, ROTBENCH):
            schema = ToolSchema(data)
            for atom in self.atomizer.atomize(schema):
                self.assertNotIn("MASK", self.atomizer.delete(schema, [atom]).render())
                self.assertNotIn("\u2026", self.atomizer.delete(schema, [atom]).render())

    def test_single_word_text_is_an_atom_and_masks_to_a_bare_marker(self):
        tool = {"name": "t", "description": "Optional."}
        atoms = self.atomize(tool)
        self.assertEqual([a.kind for a in atoms], ["description"])
        self.assertEqual(self.atomizer.mask(ToolSchema(tool), atoms).to_dict()["description"], "[MASK:description]")
        self.assertNotIn("description", self.atomizer.delete(ToolSchema(tool), atoms).to_dict())

    def test_keep_fraction_must_be_a_proper_fraction(self):
        for bad in (0, 1, -0.1, 1.5):
            with self.assertRaises(ValueError):
                ToolSchemaAtomizer(keep_fraction=bad)

    def test_delete_enum_value_and_whole_enum(self):
        atoms = self.atomize(ROTBENCH)
        enum = next(a for a in atoms if a.path == ("parameters", "properties", "visibility", "enum"))
        values = children_of(atoms, enum)
        one = self.atomizer.delete(ToolSchema(ROTBENCH), [values[1]]).to_dict()
        self.assertEqual(one["parameters"]["properties"]["visibility"]["enum"], ["default", "private"])
        every = self.atomizer.delete(ToolSchema(ROTBENCH), values).to_dict()
        self.assertNotIn("enum", every["parameters"]["properties"]["visibility"])
        whole = self.atomizer.delete(ToolSchema(ROTBENCH), [enum]).to_dict()
        self.assertEqual(whole, every)

    def test_delete_optional_property_and_default(self):
        atoms = self.atomize(BFCL)
        default = next(a for a in atoms if a.kind == "default")
        out = self.atomizer.delete(ToolSchema(BFCL), [default]).to_dict()
        self.assertNotIn("default", out["parameters"]["properties"]["aligned"])
        prop = next(a for a in atoms if a.kind == "optional_property")
        out = self.atomizer.delete(ToolSchema(BFCL), [prop]).to_dict()
        self.assertEqual(out["parameters"]["properties"]["aligned"], {"type": "boolean"})  # key and type stay, content goes
        self.assertEqual(list(out["parameters"]["properties"]), ["repos", "aligned"])

    def test_ancestor_subsumes_descendants_and_order_does_not_matter(self):
        atoms = self.atomize(ROTBENCH)
        everything = self.atomizer.delete(ToolSchema(ROTBENCH), atoms).to_dict()
        coarse = self.atomizer.delete(ToolSchema(ROTBENCH), roots(atoms)).to_dict()
        reversed_ = self.atomizer.delete(ToolSchema(ROTBENCH), list(reversed(atoms))).to_dict()
        self.assertEqual(everything, coarse)
        self.assertEqual(everything, reversed_)

    def test_stale_atom_is_rejected(self):
        atoms = self.atomize(ROTBENCH)
        sentence = next(a for a in atoms if a.kind == "description_sentence")
        edited = copy.deepcopy(ROTBENCH)
        edited["description"] = "Totally different. Text here."
        with self.assertRaises(ValueError):
            self.atomizer.delete(ToolSchema(edited), [sentence])


WITH_DEFAULT = copy.deepcopy(ROTBENCH)
WITH_DEFAULT["parameters"]["properties"]["visibility"]["default"] = "default"


class MaskTest(unittest.TestCase):
    quarter = ToolSchemaAtomizer(keep_fraction=0.25)

    def setUp(self):
        self.schema = ToolSchema(WITH_DEFAULT)
        self.atoms = self.quarter.atomize(self.schema)
        self.by_path = {a.path: a for a in self.atoms}
        self.vis = ("parameters", "properties", "visibility")

    def masked(self, *paths):
        return self.quarter.mask(self.schema, [self.by_path[p] for p in paths]).to_dict()

    def test_sentence_leaves_a_marker_that_names_the_kind(self):
        out = self.masked(("description", 1))
        self.assertEqual(out["description"], "Creates a new event. Does [MASK:description_sentence] Returns the event id.")

    def test_whole_text_keeps_its_head_then_the_marker(self):
        out = self.masked(self.vis + ("description",))
        self.assertEqual(out["parameters"]["properties"]["visibility"]["description"], "Visibility is [MASK:param_description]")

    def test_enum_value_is_replaced_in_place(self):
        out = self.masked(self.vis + ("enum", 1))
        self.assertEqual(out["parameters"]["properties"]["visibility"]["enum"], ["default", "[MASK:enum_value]", "private"])

    def test_enum_default_and_property_keep_their_key_with_a_marker(self):
        vis = lambda out: out["parameters"]["properties"]["visibility"]
        self.assertEqual(vis(self.masked(self.vis + ("enum",)))["enum"], "[MASK:enum]")
        self.assertEqual(vis(self.masked(self.vis + ("default",)))["default"], "[MASK:default]")
        self.assertEqual(self.masked(self.vis)["parameters"]["properties"]["visibility"],
                         {"type": "string", "description": "[MASK:optional_property]"})  # key and type stay

    def test_mask_differs_from_delete(self):
        """The masked schema carries a marker and the head of a text; the deleted one carries neither."""
        for atom in self.atoms:
            masked, deleted = self.quarter.mask(self.schema, [atom]).to_dict(), self.quarter.delete(self.schema, [atom]).to_dict()
            self.assertNotEqual(masked, self.schema.to_dict())
            self.assertNotEqual(masked, deleted)

    def test_ancestor_marker_covers_descendants(self):
        out = self.masked(self.vis, self.vis + ("enum", 1))
        self.assertEqual(out["parameters"]["properties"]["visibility"],
                         {"type": "string", "description": "[MASK:optional_property]"})

    def test_kind_toggle_off_gives_a_plain_marker_everywhere(self):
        plain = ToolSchemaAtomizer(keep_fraction=0.25, mask_with_kind=False)
        atoms = {a.path: a for a in plain.atomize(self.schema)}
        vis = lambda out: out["parameters"]["properties"]["visibility"]
        out = plain.mask(self.schema, [atoms[("description", 1)]]).to_dict()
        self.assertEqual(out["description"], "Creates a new event. Does [MASK] Returns the event id.")
        out = plain.mask(self.schema, [atoms[self.vis + ("enum", 1)]]).to_dict()
        self.assertEqual(vis(out)["enum"], ["default", "[MASK]", "private"])
        self.assertEqual(vis(plain.mask(self.schema, [atoms[self.vis + ("default",)]]).to_dict())["default"], "[MASK]")
        self.assertEqual(plain.mask(self.schema, [atoms[self.vis]]).to_dict()["parameters"]["properties"]["visibility"],
                         {"type": "string", "description": "[MASK]"})
        self.assertEqual(plain.mask(self.schema, [atoms[self.vis + ("description",)]]).to_dict()["parameters"]["properties"]["visibility"]["description"], "Visibility is [MASK]")

    def test_kind_toggle_defaults_on(self):
        self.assertTrue(ToolSchemaAtomizer().mask_with_kind)

    def test_markers_are_configurable(self):
        custom = ToolSchemaAtomizer(keep_fraction=0.25, mask_kind_marker="<fill {kind}>")
        sentence = next(a for a in custom.atomize(self.schema) if a.path == ("description", 1))
        self.assertIn("<fill description_sentence>", custom.mask(self.schema, [sentence]).to_dict()["description"])


if __name__ == "__main__":
    unittest.main()
