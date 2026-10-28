"""Tier 1 of TODOs.md 3b: condition names, ordered deletion under VGC's parent/child rules, the E15 sheet's sampling."""
import json
import random
import unittest
from pathlib import Path

from examples.build_e15_sheet import score_bin
from examples.build_tier1 import ordered_deletion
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

    def test_score_bins(self):
        self.assertEqual([score_bin(s) for s in (0.0, 0.49, 0.5, 0.8, 0.95, 1.0)],
                         ["<0.5", "<0.5", "0.5-0.8", "0.8-0.95", ">=0.95", ">=0.95"])


if __name__ == "__main__":
    unittest.main()
