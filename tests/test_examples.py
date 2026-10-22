"""Every demo in examples/ must still run, so a change to the code cannot leave a demo stale."""
import contextlib
import io
import runpy
import unittest
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


class ExamplesTest(unittest.TestCase):
    def test_every_demo_runs_and_prints(self):
        demos = sorted(EXAMPLES.glob("demo_*.py"))
        self.assertGreaterEqual(len(demos), 5)
        for demo in demos:
            with self.subTest(demo=demo.name):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    runpy.run_path(str(demo), run_name="__main__")
                self.assertTrue(out.getvalue().strip())

    def test_atomizer_demo_labels_name_the_atoms_it_deletes(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            runpy.run_path(str(EXAMPLES / "demo_atomizer.py"), run_name="__main__")
        text = out.getvalue()
        self.assertIn("### DELETE a2 description_sentence", text)  # "Does not send invites." is a2, not a1
        self.assertIn("### DELETE a5 optional_property", text)
        self.assertNotIn("whole subtree", text)


if __name__ == "__main__":
    unittest.main()
