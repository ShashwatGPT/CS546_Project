"""Statistics over score tables, checked against the toy pipeline whose scores are known."""
import csv
import os
import tempfile
import unittest

from examples.demo_pipeline import TOOL, run
from vgc import ToolSchema, ToolSchemaAtomizer, stats

SCHEMA = ToolSchema(TOOL)
ATOMIZER = ToolSchemaAtomizer()
_, SCORES = run([1.0])
ENTRIES = [(SCHEMA, SCORES)]


def by_key(rows, key):
    return {r[key]: r for r in rows}


class ComponentStatsTest(unittest.TestCase):
    def test_kind_table_summarises_each_kind(self):
        rows = by_key(stats.kind_table(ENTRIES, ATOMIZER, taus=(0.95, 0.9)), "kind")
        self.assertEqual(rows["enum_value"]["n"], 3)
        self.assertEqual(rows["enum_value"]["mean"], 1.0)
        self.assertAlmostEqual(rows["enum"]["mean"], 0.92)
        self.assertEqual(rows["enum"]["pass@0.95"], 0.0)
        self.assertEqual(rows["enum"]["pass@0.9"], 1.0)
        self.assertEqual(rows["default"]["n"], 1)
        self.assertEqual(rows["description_sentence"]["n"], 3)
        self.assertEqual(rows["description_sentence"]["min"], 0.0)  # "Does not send invites." cannot be guessed
        self.assertGreater(rows["description"]["mean_chars"], rows["enum_value"]["mean_chars"])

    def test_every_atom_is_counted_once_by_kind_and_by_level(self):
        total = len(SCORES)
        self.assertEqual(sum(r["n"] for r in stats.kind_table(ENTRIES, ATOMIZER)), total)
        levels = stats.level_table(ENTRIES)
        self.assertEqual(sum(r["n"] for r in levels), total)
        self.assertEqual([r["level"] for r in levels], [0, 1, 2])

    def test_histogram_covers_every_score(self):
        rows = stats.histogram(ENTRIES, bins=10)
        self.assertEqual(sum(r["n"] for r in rows), len(SCORES))
        self.assertAlmostEqual(sum(r["share"] for r in rows), 1.0)
        self.assertEqual(rows[-1]["n"], sum(s >= 0.9 for s in SCORES.values()))  # a score of 1.0 lands in the last bin
        only_enum = stats.histogram(ENTRIES, kind="enum")
        self.assertEqual(sum(r["n"] for r in only_enum), 1)

    def test_parent_child_counts_the_leak(self):
        """The enum scores 0.92 but its three values score 1.0, so at tau=0.95 deleting all values removes the enum."""
        rows = by_key(stats.parent_child(ENTRIES, taus=(0.95, 0.9)), "parent_kind")
        self.assertEqual(rows["enum"]["leak@0.95"], 1)
        self.assertEqual(rows["enum"]["leak@0.9"], 0)
        self.assertAlmostEqual(rows["enum"]["mean_parent"], 0.92)
        self.assertEqual(rows["enum"]["mean_children"], 1.0)
        self.assertIn("description", rows)


class SweepStatsTest(unittest.TestCase):
    TAUS = [1.0, 0.99, 0.95, 0.92, 0.9, 0.5, 0.0]

    def test_sweep_matches_what_the_pipeline_actually_deletes(self):
        out, _ = run(self.TAUS)
        rows = stats.sweep_table(ENTRIES, ATOMIZER, self.TAUS)
        for row in rows:
            self.assertEqual(row["chars_after"], len(out[row["tau"]][1].render()), row["tau"])
            self.assertEqual(row["atoms_deleted"], len(out[row["tau"]][0]), row["tau"])

    def test_compression_never_falls_as_tau_falls(self):
        saved = [r["saved"] for r in stats.sweep_table(ENTRIES, ATOMIZER, self.TAUS)]
        self.assertEqual(saved, sorted(saved))
        self.assertEqual(stats.sweep_table(ENTRIES, ATOMIZER, [0.0])[0]["saved"], saved[-1])

    def test_sweep_counts_deleted_atoms_by_kind(self):
        row = stats.sweep_table(ENTRIES, ATOMIZER, [0.0])[0]
        self.assertEqual(row["deleted_description"], 1)  # the whole description, not its sentences
        self.assertEqual(row["deleted_description_sentence"], 0)

    def test_plateaus_find_the_flat_stretches(self):
        rows = stats.sweep_table(ENTRIES, ATOMIZER, self.TAUS)
        flat = stats.plateaus(rows)
        # Flat from 1.0 to 0.95 (two enum values go), then the enum itself passes at 0.92 and nothing changes down to 0.9.
        self.assertTrue(any(p["tau_from"] == 1.0 and p["tau_to"] == 0.95 and p["steps"] == 3 for p in flat), flat)
        self.assertTrue(any(p["tau_from"] == 0.92 and p["tau_to"] == 0.9 and p["steps"] == 2 for p in flat), flat)
        self.assertEqual(stats.plateaus([{"tau": 1, "chars_after": 5}, {"tau": 0, "chars_after": 4}]), [])
        self.assertEqual(stats.plateaus([]), [])


class ToolStatsTest(unittest.TestCase):
    def test_tool_table_has_one_row_per_tool_with_compressibility(self):
        rows = stats.tool_table(ENTRIES, ATOMIZER, taus=(0.95, 0.5))
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["tool"], "create_event")
        self.assertEqual(row["atoms"], len(SCORES))
        self.assertLessEqual(row["saved@0.95"], row["saved@0.5"])
        self.assertAlmostEqual(row["compressibility"], (row["saved@0.95"] + row["saved@0.5"]) / 2)

    def test_two_tools_are_ranked_by_compressibility(self):
        bare = ToolSchema({"name": "ping", "description": "Ping."})
        atoms = ATOMIZER.atomize(bare)
        rows = stats.tool_table(ENTRIES + [(bare, {atoms[0]: 0.1})], ATOMIZER, taus=(0.5,))
        self.assertEqual([r["tool"] for r in rows], ["create_event", "ping"])
        self.assertGreater(rows[0]["compressibility"], rows[1]["compressibility"])
        self.assertEqual(rows[1]["compressibility"], 0.0)  # its only atom scores below tau

    def test_spearman(self):
        self.assertAlmostEqual(stats.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(stats.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertAlmostEqual(stats.spearman([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)
        self.assertAlmostEqual(stats.spearman([1, 2, 2, 3], [1, 2, 2, 3]), 1.0)  # ties share a rank
        self.assertEqual(stats.spearman([1, 1, 1], [1, 2, 3]), 0.0)
        with self.assertRaises(ValueError):
            stats.spearman([1, 2], [1])


class OutputTest(unittest.TestCase):
    def test_render_table_aligns_columns(self):
        text = stats.render_table([{"a": 1, "b": 0.5}, {"a": 22, "b": 0.25}])
        self.assertEqual(text.splitlines()[0].split(), ["a", "b"])
        self.assertIn("0.50", text)
        self.assertEqual(stats.render_table([]), "(no rows)")

    def test_to_csv_round_trips(self):
        rows = stats.sweep_table(ENTRIES, ATOMIZER, [1.0, 0.0])
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "sweep.csv")
            stats.to_csv(rows, path)
            read = list(csv.DictReader(open(path, encoding="utf-8")))
        self.assertEqual(len(read), 2)
        self.assertEqual(int(read[0]["chars_after"]), rows[0]["chars_after"])

    def test_report_has_a_section_per_question(self):
        text = stats.report(ENTRIES, ATOMIZER, taus=[1.0, 0.5, 0.0])
        for title in ("RQ1  by component kind", "RQ1  by tree level", "RQ2  compression along the tau sweep", "RQ3  per tool"):
            self.assertIn(title, text)
        self.assertIn("model_calls", text)


if __name__ == "__main__":
    unittest.main()
