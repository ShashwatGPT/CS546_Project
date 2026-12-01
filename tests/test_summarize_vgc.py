import unittest

from examples import summarize_vgc


def tool(name, datasets, peak, comp):
    return {"tool": name, "datasets": datasets, "peakedness": peak, "name_agreement": peak / 2, "exact_name": 0.0,
            "compressibility": comp, "mean_score": comp, "atoms": 3,
            **{f"saved@{t}": comp for t in summarize_vgc.HYPERPARAMETERS.vgc_eval_taus}}


class NoisySeparationTest(unittest.TestCase):
    """rotbench_noisy tools (perturbed names) are reported on their own, never pooled into `all` (RQ3)."""

    def rows(self):
        clean = [tool(f"c{i}", ["bfcl"], i / 10, i / 10) for i in range(6)]
        noisy = [tool(f"n{i}", ["rotbench_noisy"], i / 10, 1 - i / 10) for i in range(6)]
        shared = [tool("s", ["rotbench", "rotbench_noisy"], 0.5, 0.5)]  # a tool the noise left unchanged
        return clean + noisy + shared

    def test_is_clean(self):
        self.assertTrue(summarize_vgc.is_clean({"datasets": ["rotbench", "rotbench_noisy"]}))
        self.assertFalse(summarize_vgc.is_clean({"datasets": ["rotbench_noisy"]}))

    def test_all_excludes_noisy_only_tools(self):
        out = {r["dataset"]: r for r in summarize_vgc.correlations("m", self.rows())}
        self.assertEqual(out["all"]["tools"], 7)  # 6 clean + the shared tool
        self.assertEqual(out["rotbench_noisy"]["tools"], 7)  # 6 noisy + the shared tool
        self.assertGreater(out["all"]["spearman_peakedness_vs_compressibility"], 0.9)
        self.assertLess(out["rotbench_noisy"]["spearman_peakedness_vs_compressibility"], -0.9)

    def test_terciles_labelled_by_tool_set(self):
        rows = self.rows()
        t = summarize_vgc.terciles("m", [r for r in rows if r["datasets"] == ["rotbench_noisy"]], tools="rotbench_noisy")
        self.assertEqual({r["tool_set"] for r in t}, {"rotbench_noisy"})
        self.assertEqual(sum(r["tools"] for r in t), 6)


if __name__ == "__main__":
    unittest.main()
