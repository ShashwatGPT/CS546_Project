"""Tier 1 of TODOs.md 3b: condition names, ordered deletion under VGC's parent/child rules, the E15 sheet's sampling."""
import json
import random
import unittest
from pathlib import Path

from examples.build_e15_sheet import score_bin
from examples.build_tier1 import changed_entries, ordered_deletion
from vgc import ToolSchema, ToolSchemaAtomizer
from vgc.baselines import TABLE_METHODS, parse_condition
from vgc.benchmarks import load_tasks
from vgc.core import is_within

ROOT = Path(__file__).resolve().parent.parent


class Tier1Test(unittest.TestCase):
    def test_condition_names(self):
        self.assertEqual(parse_condition("random@0.8_s2"), ("random", 0.8))
        self.assertEqual(parse_condition("inverse@0.95"), ("inverse", 0.95))
        self.assertEqual(parse_condition("xfer_vgc_text@0.5"), ("xfer_vgc_text", 0.5))
        self.assertEqual(parse_condition("vgc_kind_b"), ("vgc_kind", 0.0))
        for name in ("random", "inverse", "xfer_vgc", "xfer_vgc_text", "vgc_kind"):
            self.assertIn(name, TABLE_METHODS)
        with self.assertRaises(ValueError):
            parse_condition("random@0.8_sx")

    def test_ordered_deletion_keeps_the_contract_and_the_parent_child_rules(self):
        atomizer = ToolSchemaAtomizer()
        tool = next(t for task in load_tasks("bfcl", ROOT / "data") for t in task.tools
                    if len(atomizer.atomize(ToolSchema(t))) > 6)
        atoms = atomizer.atomize(ToolSchema(tool))
        order = list(atoms)
        random.Random(0).shuffle(order)
        for k in range(len(order) + 1):
            deleted = ordered_deletion(atoms, order, k)
            self.assertTrue(set(deleted) <= set(order[:k]))
            self.assertFalse(any(is_within(a.path, b.path) for a in deleted for b in deleted))  # coarsest only
            new = atomizer.delete(ToolSchema(tool), deleted).to_dict()
            self.assertEqual(new["name"], tool["name"])
            props = tool.get("parameters", {}).get("properties", {})
            self.assertEqual(set(new.get("parameters", {}).get("properties", {})), set(props))
            self.assertEqual(new.get("parameters", {}).get("required"), tool.get("parameters", {}).get("required"))

    def test_history_aware_conditions_keep_called_tools(self):
        from examples.run_baselines import called_tools, task_tools
        task = next(t for t in load_tasks("rotbench", ROOT / "data") if t.history)
        called = called_tools(task)
        self.assertTrue(called)
        table = {"vgc@0.5": {ToolSchema(t).fingerprint(): {"name": t["name"]} for t in task.tools}}
        out = task_tools(task, "hist_vgc@0.5", table)
        for original, new in zip(task.tools, out):
            self.assertEqual(new, original if original["name"] in called else {"name": original["name"]})
        self.assertEqual(parse_condition("hist_vgc_text@0.8"), ("hist_vgc_text", 0.8))

    def test_judge_agreement_statistics(self):
        from examples.build_tier1 import kappa, ranks, spearman
        self.assertEqual(ranks([0.5, 0.2, 0.5, 1.0]), [2.5, 1.0, 2.5, 4.0])
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertAlmostEqual(kappa([1, 1, 0, 0], [1, 1, 0, 0]), 1.0)
        self.assertAlmostEqual(kappa([1, 1, 0, 0], [1, 0, 0, 0]), 0.5)
        self.assertEqual(parse_condition("vgc_text_j70b@0.8"), ("vgc_text_j70b", 0.8))
        self.assertEqual(parse_condition("vgc_k3@0.7"), ("vgc_k3", 0.7))

    def test_easytool_rewrites_descriptions_only_and_falls_back(self):
        from examples.rewrite_easytool import rewrite
        from vgc.baselines import descriptions, map_descriptions
        tool = next(t for task in load_tasks("bfcl", ROOT / "data") for t in task.tools if len(descriptions(t)) > 1)
        texts = list(dict.fromkeys(descriptions(tool)))

        class Client:
            def __init__(self, replies):
                self.replies = list(replies)

            def complete(self, prompt, purpose):
                return self.replies.pop(0)

        pairs, failures = rewrite(Client([json.dumps([f"short {i}" for i in range(len(texts))])]), tool)
        self.assertEqual((failures, [p[0] for p in pairs]), (0, texts))
        new = map_descriptions(tool, lambda t, m=dict(pairs): m[t])
        self.assertEqual(new["name"], tool["name"])
        self.assertEqual(set(new["parameters"]["properties"]), set(tool["parameters"]["properties"]))
        pairs, failures = rewrite(Client(["not json", "[]"]), tool)
        self.assertEqual((failures, pairs), (1, [[t, t] for t in texts]))
        self.assertEqual(parse_condition("easytool"), ("easytool", 1.0))
        self.assertEqual(parse_condition("selective_context@0.5"), ("selective_context", 0.5))

    def test_contrast_neighbours_are_lexically_close(self):
        from examples.score_contrast import bm25_neighbours
        tools = list(load_tasks("metatool", ROOT / "data")[0].tools)
        near = bm25_neighbours(tools)
        self.assertEqual(len(near["ResearchHelper"]), 5)
        self.assertIn("ResearchFinder", near["ResearchHelper"])
        self.assertNotIn("ResearchHelper", near["ResearchHelper"])

    def test_opaque_names_and_retrieval_views(self):
        from examples.run_baselines import task_view
        from vgc.benchmarks import score
        task = next(t for t in load_tasks("bfcl", ROOT / "data") if len(t.tools) > 1)
        view, tools = task_view(task, "opaque_none", {})
        self.assertEqual([t["name"] for t in tools], [f"tool_{i}" for i in range(1, len(task.tools) + 1)])
        name = next(iter(view.gold[0]))
        self.assertTrue(score(view, json.dumps({"name": name, "arguments": {}}))["selection"])
        meta = load_tasks("metatool", ROOT / "data")[0]
        view, tools = task_view(meta, "bm25top5", {})
        self.assertEqual(len(tools), 5)
        self.assertEqual(view.gold, meta.gold)
        self.assertEqual(parse_condition("bm25top10_vgc_text@0.8"), ("bm25top", 10.0))

    def test_name_scrubbing(self):
        from examples.run_baselines import scrub_name
        for name, text, want, n in [("Agones", "Agones provides soccer results.", "tool_7 provides soccer results.", 1),
                                    ("ResearchHelper", "Research Helper finds; researchhelper.", "tool_7 finds; tool_7.", 2),
                                    ("get_weather", "Call get_weather or get weather.", "Call tool_7 or tool_7.", 2),
                                    ("Agones", "Agonestic is unrelated.", "Agonestic is unrelated.", 0)]:
            self.assertEqual(scrub_name({"name": name, "description": text}, name, "tool_7"),
                             ({"name": name, "description": want}, n))
        self.assertEqual(parse_condition("opaque_scrub_vgc@0.5"), ("opaque_scrub", 0.5))
        self.assertEqual(parse_condition("dense10_vgc@0.5"), ("dense", 10.0))

    def test_keepstruct_never_deletes_structural_atoms(self):
        from examples.build_e21_kinds import tables
        from vgc.baselines import STRUCT_KINDS, TABLE_METHODS
        self.assertEqual(parse_condition("vgc_keepstruct@0.8"), ("vgc_keepstruct", 0.8))
        self.assertIn("vgc_keepstruct", TABLE_METHODS)
        atomizer = ToolSchemaAtomizer()
        tool = next(t for task in load_tasks("bfcl", ROOT / "data") for t in task.tools
                    if any(a.kind in STRUCT_KINDS for a in atomizer.atomize(ToolSchema(t))))
        schema = ToolSchema(tool)
        atoms = atomizer.atomize(schema)
        fp = schema.fingerprint()
        out = tables({fp: {a: 1.0 for a in atoms}}, {fp: (tool, ["bfcl"])}, atomizer)
        kept = atomizer.atomize(ToolSchema(out["vgc_keepstruct@0.8"][fp]))
        self.assertEqual(sorted(a.path for a in kept if a.kind in STRUCT_KINDS),
                         sorted(a.path for a in atoms if a.kind in STRUCT_KINDS))
        self.assertLess(len(json.dumps(out["vgc_keepstruct@0.8"][fp])), len(json.dumps(tool)))

    def test_rebuild_compares_only_rebuilt_tools(self):
        old = {"vgc_kind_a": {"clean": {"d": 1}, "noisy_only": {"d": 2}}}
        self.assertEqual(changed_entries(old, {"vgc_kind_a": {"clean": {"d": 1}}}), [])
        self.assertEqual(changed_entries(old, {}), [])
        self.assertEqual(changed_entries(old, {"vgc_kind_a": {"clean": {"d": 3}}}), [("vgc_kind_a", "clean")])

    def test_score_bins(self):
        self.assertEqual([score_bin(s) for s in (0.0, 0.49, 0.5, 0.8, 0.95, 1.0)],
                         ["<0.5", "<0.5", "0.5-0.8", "0.8-0.95", ">=0.95", ">=0.95"])


if __name__ == "__main__":
    unittest.main()
