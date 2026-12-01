import contextlib
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

from examples import rotbench_noise

MODEL = "qwen2.5_7b-instruct-q8_0"
SIZES = {"1": 4, "3": 2}


def clean_tasks():
    return [(f"rotbench_{i}", "TG") for i in range(SIZES["1"])] + \
           [(f"rotbench_t3_{i}", "turn3/TG") for i in range(SIZES["3"])]


def noisy_tasks():
    """slight: two copies of each clean task, union: one, for both turns (index i is clean i % N)."""
    out = []
    for level, copies in (("slight", 2), ("union", 1)):
        out += [(f"rotbench_{level}_{i}", f"{level}/TG") for i in range(copies * SIZES["1"])]
        out += [(f"rotbench_t3_{level}_{i}", f"{level}/turn3/TG") for i in range(copies * SIZES["3"])]
    return out


def write_rows(root, dataset, condition, tasks, wrong=(), tokens=100):
    folder = Path(root) / "baselines" / MODEL / dataset
    folder.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps({"id": i, "category": c, "ts": True, "pi": True, "cf": i not in wrong,
                         "schema_tokens": tokens, "error": None}) for i, c in tasks]
    (folder / f"{condition}.jsonl").write_text("\n".join(lines) + "\n")


class HelpersTest(unittest.TestCase):
    def test_level_turn(self):
        self.assertEqual(rotbench_noise.level_turn("heavy/TG"), ("heavy", "1"))
        self.assertEqual(rotbench_noise.level_turn("heavy/turn3/TG"), ("heavy", "3"))
        self.assertEqual(rotbench_noise.level_turn("union/turn3/AM"), ("union", "3"))

    def test_clean_id(self):
        sizes = {"1": 105, "3": 70}
        self.assertEqual(rotbench_noise.clean_id("rotbench_slight_0", sizes), "rotbench_0")
        self.assertEqual(rotbench_noise.clean_id("rotbench_heavy_107", sizes), "rotbench_2")
        self.assertEqual(rotbench_noise.clean_id("rotbench_t3_medium_71", sizes), "rotbench_t3_1")
        self.assertEqual(rotbench_noise.clean_id("rotbench_t3_union_69", sizes), "rotbench_t3_69")


class EndToEndTest(unittest.TestCase):
    def run_tables(self, root):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(rotbench_noise.main(["--runs", root, "--jobs", "1"]), 0)
        read = lambda name: list(csv.DictReader((Path(root) / "baselines" / name).read_text().splitlines()))
        return read("rotbench_noisy_by_level.csv"), read("rotbench_noise_robustness.csv"), out.getvalue()

    def test_tables(self):
        with tempfile.TemporaryDirectory() as root:
            write_rows(root, "rotbench", "none", clean_tasks())
            write_rows(root, "rotbench", "vgc@0.8", clean_tasks(), tokens=80)
            write_rows(root, "rotbench_noisy", "none", noisy_tasks())
            # one of the two slight copies of clean task 0 fails, and its union copy fails
            write_rows(root, "rotbench_noisy", "vgc@0.8", noisy_tasks(), wrong={"rotbench_slight_0", "rotbench_union_0"},
                       tokens=60)
            write_rows(root, "rotbench_noisy", "last@0.5", noisy_tasks())  # no clean run: by-level rows only
            write_rows(root, "rotbench_noisy", "first@0.5", noisy_tasks()[:-1])  # incomplete: skipped
            levels, robust, printed = self.run_tables(root)

        self.assertIn("first@0.5: incomplete", printed)
        self.assertIn("rotbench last@0.5: missing", printed)
        self.assertFalse([r for r in levels if r["condition"] == "first@0.5"])

        cell = {(r["condition"], r["level"], r["turn"]): r for r in levels}
        r = cell[("vgc@0.8", "slight", "1")]
        self.assertEqual(int(r["n"]), 8)
        self.assertAlmostEqual(float(r["delta"]), -1 / 8)
        self.assertEqual((int(r["gained"]), int(r["lost"])), (0, 1))
        self.assertAlmostEqual(float(r["p_holm"]), 1.0)
        self.assertAlmostEqual(float(r["schema_saved"]), 0.4)
        self.assertEqual(int(cell[("vgc@0.8", "all", "all")]["n"]), 18)
        self.assertEqual(int(cell[("vgc@0.8", "union", "3")]["n"]), 2)
        self.assertEqual(cell[("none", "all", "all")]["mcnemar_p"], "")
        self.assertIn(("last@0.5", "all", "all"), cell)

        rob = {(r["condition"], r["turn"], r["level"]): r for r in robust}
        self.assertFalse([r for r in robust if r["condition"] == "last@0.5"])
        r = rob[("vgc@0.8", "1", "slight")]
        self.assertEqual((int(r["n_items"]), int(r["n_noisy_tasks"])), (4, 8))  # clustered by clean task
        self.assertAlmostEqual(float(r["did"]), -0.5 / 4)
        self.assertAlmostEqual(float(r["clean_drop"]), 0.0)
        r = rob[("vgc@0.8", "1", "all")]  # clean task 0: 2 of its 3 copies fail
        self.assertEqual(int(r["n_noisy_tasks"]), 12)
        self.assertAlmostEqual(float(r["did"]), -(2 / 3) / 4, places=5)
        self.assertNotEqual(r["p_holm"], "")
        self.assertEqual(rob[("vgc@0.8", "1", "slight")]["p_holm"], "")  # per-level rows: supporting only
        self.assertAlmostEqual(float(rob[("vgc@0.8", "3", "all")]["did"]), 0.0)
        noise = rob[("none", "1", "all")]
        self.assertEqual(noise["comparison"], "noise_cost")
        self.assertAlmostEqual(float(noise["did"]), 0.0)


if __name__ == "__main__":
    unittest.main()
