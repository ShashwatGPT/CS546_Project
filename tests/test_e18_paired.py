import contextlib
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

from examples import e18_paired

MODEL = "qwen2.5_7b-instruct-q8_0"


def write_rows(root, dataset, condition, correct, tokens):
    folder = Path(root) / "baselines" / MODEL / dataset
    folder.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps({"id": f"t{i}", "selection": bool(c), "schema_tokens": tokens}) for i, c in enumerate(correct)]
    (folder / f"{condition}.jsonl").write_text("\n".join(lines) + "\n")


class StatsTest(unittest.TestCase):
    def test_holm(self):
        self.assertEqual(e18_paired.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
        self.assertEqual(e18_paired.holm([0.5, 0.9]), [1.0, 1.0])

    def test_sign_flip(self):
        self.assertEqual(e18_paired.sign_flip_p([0, 0, 0]), 1.0)
        self.assertLess(e18_paired.sign_flip_p([1.0] * 20, samples=2000), 0.01)
        self.assertGreater(e18_paired.sign_flip_p([1.0, -1.0] * 10, samples=2000), 0.5)


class EndToEndTest(unittest.TestCase):
    def test_tables(self):
        with tempfile.TemporaryDirectory() as root:
            n = 40
            write_rows(root, "metatool", "none", [1] * n, 100)
            for tau in e18_paired.TAUS:
                write_rows(root, "metatool", f"vgc@{tau:g}", [1] * 30 + [0] * 10, 80)
                write_rows(root, "metatool", f"inverse@{tau:g}", [1] * 10 + [0] * 30, 80)
                for s in e18_paired.SEEDS:
                    write_rows(root, "metatool", f"random@{tau:g}_s{s}", [1] * 20 + [0] * 20, 80 if s else 79)
            write_rows(root, "metatool", "xfer_vgc@0.8", [1] * 35 + [0] * 5, 90)  # saving 0.1: halfway none-vgc
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(e18_paired.main(["--runs", root]), 0)
            with open(Path(root) / "baselines/e18_paired.csv") as f:
                rows = list(csv.DictReader(f))
            pooled = [r for r in rows if r["comparison"] == "vgc_vs_random"]
            self.assertEqual(len(pooled), 3)
            r = pooled[0]
            self.assertAlmostEqual(float(r["diff"]), 0.25)
            self.assertEqual(r["test"], "sign_flip")
            self.assertEqual(r["saving_flag"], "1")  # seed 0 saves 21%, vgc 20%
            self.assertGreaterEqual(float(r["p_holm"]), float(r["p"]))
            inverse = [r for r in rows if r["comparison"] == "vgc_vs_inverse"][0]
            self.assertEqual((inverse["test"], inverse["saving_flag"], inverse["n"]), ("mcnemar", "0", "40"))
            self.assertAlmostEqual(float(inverse["diff"]), 0.5)
            self.assertEqual(sum(r["p_holm"] == "" for r in rows), len(rows) - 6)
            with open(Path(root) / "baselines/e20_matched.csv") as f:
                xfer = list(csv.DictReader(f))
            self.assertEqual(len(xfer), 1)
            self.assertEqual((xfer[0]["own_lower"], xfer[0]["weight"]), ("none", "0.5"))
            self.assertAlmostEqual(float(xfer[0]["acc_own_interp"]), 0.875)
            self.assertAlmostEqual(float(xfer[0]["diff"]), 0.0)


if __name__ == "__main__":
    unittest.main()
