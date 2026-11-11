"""Work units of the Campus Cluster pool: live claims are exclusive, stale or requeued claims are taken over, and
dependencies gate the VGC conditions and the final units."""
import contextlib
import io
import tempfile
import unittest
from unittest import mock

from examples import campuscluster_pool as pool


def run(root, *argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = pool.main([root, *argv])
    return code, out.getvalue().strip()


class PoolTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.jobs = {"10": ("RUNNING", "0"), "11": ("RUNNING", "0"), "12": ("RUNNING", "0")}
        patcher = mock.patch.object(pool, "job_state", lambda job: self.jobs.get(job, (None, None)))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_live_claims_are_exclusive_and_dead_ones_are_taken_over(self):
        self.assertEqual(run(self.root, "claim", "10", "0", "NVIDIA H100 80GB HBM3")[1], "score_qwen")
        self.assertEqual(run(self.root, "claim", "11", "0", "NVIDIA H100 80GB HBM3")[1], "score_llama")
        self.assertEqual(run(self.root, "claim", "12", "0", "NVIDIA A40")[1], "base_llama_none")
        run(self.root, "done", "base_llama_none")
        self.jobs["10"] = ("PENDING", "1")  # requeued
        self.assertEqual(run(self.root, "claim", "12", "0", "NVIDIA H100 80GB HBM3")[1], "score_qwen")

    def test_vgc_waits_for_scoring_and_check_for_everything(self):
        units = dict(pool.units())
        # experiment 10: 2 scoring, 13 missing baselines, 26 VGC, 2 peakedness, rerun, check; tier 1: 40 clean,
        # the noisy build and 40 noisy, and their rerun
        # E21: 3 models x (scoring, 11, 10 VGC, peakedness); E14: 6 conditions x 2 models, clean and noisy RoTBench
        # E15b: 2 judge + build + 12; E11: 2 judge + build + 10
        # E24: selective context + 2 rewrites + build + 8
        # E13: 2 contrast + build + 6
        # E16: 8, E22: 8, after t3build
        # E16 scrubbed: 8, E22 dense: 10, after t3bbuild
        # E21K: build + 16; keepstruct for 7B/8B/70B: build + 6, and the 7B/8B table builds wait for its build
        # Extensions at scale (3 large models): noisy scoring, 11 baselines and 10 VGC; 12 E18; 2 E12; E24 rewrites,
        # their build and 4 conditions
        self.assertEqual(len(units), 45 + 40 + 41 + 1 + 1 + 3 * 23 + 24 + 15 + 13 + 12 + 9 + 17 + 19 + 1 + 16 + 1 + 6
                         + 3 * (1 + 11 + 10 + 12 + 2 + 1 + 4) + 1
                         # E16, E22 and E14 at scale; the noisy tables, then E18/E12 and E14 on rotbench_noisy
                         + 3 * (8 + 9 + 6) + 1 + 3 * (14 + 6)
                         # E24 on rotbench_noisy: 5 rewrites, Selective-Context, the 7B/8B build, 5 x 4 conditions
                         + 5 + 1 + 1 + 5 * 4)
        self.assertEqual(units["x24n_qwen_easytool"], ("x24nbuild",))
        self.assertEqual(units["x24n_l70_easytool"], ("x18nbuild",))
        self.assertEqual(units["x24n_q32_selective_context@0.5"], ("x24nsc",))
        self.assertIn("x10_l70_vgc_text@0.5", units["x16_q32_opaque_vgc@0.8"])
        self.assertIn("x10_q14_none", units["x24nrewrite_q14"])
        self.assertEqual(units["x24nrewrite_qwen"], ())
        self.assertEqual(units["x24nbuild"], ("x24nrewrite_qwen", "x24nrewrite_llama"))
        self.assertEqual(units["x18nbuild"][:6], ("x10score_q14", "x10score_q32", "x10score_l70", "x24nrewrite_q14",
                                                  "x24nrewrite_q32", "x24nrewrite_l70"))
        self.assertEqual(len(units["x18nbuild"]), 6 + 63)
        self.assertEqual(units["x18n_l70_random@0.5_s2"], ("x18nbuild",))
        self.assertEqual(units["x14n_q14_hist_vgc_text@0.8"], ("x18nbuild",))
        self.assertEqual(units["x10_l70_vgc@0.8"], ("x10score_l70",))
        self.assertEqual(units["x10_q14_none"], ())
        self.assertEqual(units["x24_q32_easytool"], ("x24build",))
        self.assertEqual(units["x24_q32_selective_context@0.5"], ())
        self.assertIn("e21ksbuild", units["e15bbuild"])
        self.assertIn("e21ksbuild", units["e11build"])
        self.assertEqual(units["e22_qwen_dense10_vgc@0.5"], ("t3bbuild",))
        self.assertEqual(units["e24_llama_easytool"], ("e24build",))
        self.assertEqual(units["e24_llama_selective_context@0.25"], ("e24sc",))
        self.assertEqual(units["e11_qwen_vgc_k3@0.7"], ("e11build",))
        self.assertEqual(units["t1n_qwen_vgc_kind_a"], ("t1nbuild",))
        self.assertEqual(units["t1nbuild"], ("score_qwen", "score_llama"))
        self.assertNotIn("base_qwen_none", units)
        self.assertIn("base_llama_none", units)
        self.assertEqual(units["vgc_qwen_vgc@0.9"], ("score_qwen",))
        for unit in units:
            if unit not in ("rerun", "check") and not unit.startswith(("t1", "e")):
                run(self.root, "done", unit)
        self.assertEqual(run(self.root, "claim", "10", "0", "NVIDIA H100 80GB HBM3")[1], "rerun")
        self.assertEqual(run(self.root, "claim", "11", "0", "NVIDIA H100 80GB HBM3")[1], "t1_qwen_random@0.95_s0")
        run(self.root, "done", "rerun")
        self.assertEqual(run(self.root, "claim", "12", "0", "NVIDIA H100 80GB HBM3")[1], "check")
        for unit in units:
            run(self.root, "done", unit)
        self.assertEqual(run(self.root, "status")[0], 1)
        self.assertEqual(run(self.root, "datasets", "t1_qwen_xfer_vgc_text@0.5")[1], "bfcl rotbench")
        self.assertEqual(run(self.root, "datasets", "t1n_qwen_vgc_kind_b")[1], "rotbench_noisy")

    def test_scoring_only_goes_to_the_scoring_gpu(self):
        self.assertEqual(run(self.root, "claim", "10", "0", "NVIDIA A100-SXM4-80GB")[1], "base_llama_none")
        self.assertEqual(run(self.root, "paths", "vgc_llama_vgc@0.9")[1],
                         "runs/baselines/llama3.1_8b-instruct-q8_0/rotbench_noisy/vgc@0.9.jsonl "
                         "runs/baselines/llama3.1_8b-instruct-q8_0/run_meta.json")

    def test_large_models_need_enough_gpu_memory(self):
        from examples.campuscluster_pool import fits
        self.assertFalse(fits("e21base_l70_none", "NVIDIA A40", 46068))
        self.assertTrue(fits("e21base_l70_none", "NVIDIA A100-SXM4-80GB", 81920))
        self.assertTrue(fits("e21base_q32_none", "NVIDIA A40", 46068))
        self.assertFalse(fits("e21score_q14", "NVIDIA A100-SXM4-80GB", 81920))
        self.assertTrue(fits("e21score_q14", "NVIDIA H100 80GB HBM3", 81559))
        self.assertTrue(fits("base_llama_none", "NVIDIA A40", 46068))
        self.assertFalse(fits("x16_l70_opaque_none", "NVIDIA A40", 46068))
        self.assertTrue(fits("x22_q14_dense5", "NVIDIA A40", 46068))
        self.assertTrue(fits("x18nbuild", "NVIDIA A40", 46068))
        self.assertTrue(fits("x24nrewrite_llama", "NVIDIA A40", 46068))
        self.assertFalse(fits("x24nrewrite_l70", "NVIDIA A40", 46068))
        self.assertTrue(fits("x24n_qwen_selective_context@0.25", "NVIDIA A40", 46068))
        self.assertTrue(fits("e21ks_qwen_vgc_keepstruct@0.8", "NVIDIA A40", 46068))
        self.assertFalse(fits("e21ks_l70_vgc_keepstruct@0.8", "NVIDIA A40", 46068))
        self.assertTrue(fits("e21ksbuild", "NVIDIA A40", 46068))
        self.assertFalse(fits("e15bjudge_qwen", "NVIDIA H100 80GB HBM3", 46068))
        self.assertTrue(fits("e15bjudge_qwen", "NVIDIA H100 80GB HBM3", 81559))
        self.assertFalse(fits("e11judge_qwen", "NVIDIA A100-SXM4-80GB", 81920))
        self.assertFalse(fits("x18_l70_inverse@0.5", "NVIDIA A40", 46068))
        self.assertTrue(fits("x18_q14_inverse@0.5", "NVIDIA A40", 46068))
        self.assertFalse(fits("x10score_q14", "NVIDIA A40", 46068))
        self.assertTrue(fits("x10score_l70", "NVIDIA H100 80GB HBM3", 81559))
        self.assertTrue(fits("x24build", "NVIDIA A40", 46068))

    def test_large_counts_units_an_a40_cannot_run(self):
        from examples.campuscluster_pool import fits, units
        left = int(run(self.root, "large")[1])
        self.assertEqual(left, sum(1 for u, _ in units() if not fits(u, "NVIDIA A40", 46068)))
        self.assertGreater(left, 0)
        run(self.root, "done", "e21base_l70_none")
        self.assertEqual(int(run(self.root, "large")[1]), left - 1)

    def test_a_unit_is_given_up_after_three_failures(self):
        for _ in range(3):
            self.assertEqual(run(self.root, "claim", "10", "0", "NVIDIA H100 80GB HBM3")[1], "score_qwen")
            run(self.root, "fail", "score_qwen", "10", "status 1")
        self.assertEqual(run(self.root, "claim", "10", "0", "NVIDIA H100 80GB HBM3")[1], "score_llama")
        self.assertIn("gave up on ['score_qwen']", run(self.root, "status")[1])


if __name__ == "__main__":
    unittest.main()
