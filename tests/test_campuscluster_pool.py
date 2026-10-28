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
        self.assertEqual(run(self.root, "claim", "10", "0")[1], "score_qwen")
        self.assertEqual(run(self.root, "claim", "11", "0")[1], "score_llama")
        self.assertEqual(run(self.root, "claim", "12", "0")[1], "drift_qwen")
        run(self.root, "done", "drift_qwen")
        self.jobs["10"] = ("PENDING", "1")  # requeued
        self.assertEqual(run(self.root, "claim", "12", "0")[1], "score_qwen")

    def test_vgc_waits_for_scoring_and_check_for_everything(self):
        units = dict(pool.units())
        self.assertEqual(len(units), 56)
        self.assertEqual(units["vgc_qwen_vgc@0.9"], ("score_qwen",))
        for unit in units:
            if unit not in ("rerun", "check"):
                run(self.root, "done", unit)
        self.assertEqual(run(self.root, "claim", "10", "0")[1], "rerun")
        self.assertEqual(run(self.root, "claim", "11", "0")[1], "")
        run(self.root, "done", "rerun")
        self.assertEqual(run(self.root, "claim", "11", "0")[1], "check")
        run(self.root, "done", "check")
        self.assertEqual(run(self.root, "status")[0], 1)

    def test_a_unit_is_given_up_after_three_failures(self):
        for _ in range(3):
            self.assertEqual(run(self.root, "claim", "10", "0")[1], "score_qwen")
            run(self.root, "fail", "score_qwen", "10", "status 1")
        self.assertEqual(run(self.root, "claim", "10", "0")[1], "score_llama")
        self.assertIn("gave up on ['score_qwen']", run(self.root, "status")[1])


if __name__ == "__main__":
    unittest.main()
