"""The results root defaults to runs/, and VGC_RUNS_ROOT moves every reader and writer to another setting's root; the
environment check picks this user's `ollama serve` on the client's port and reads a GPU lock with nvidia-smi."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from examples import check_environment

ROOT = Path(__file__).resolve().parent.parent
# build_vgc and plot_baselines need the .venv-baselines packages, so they are left out here.
MODULES = ["run_baselines", "score_vgc", "run_peakedness", "summarize_baselines", "summarize_vgc"]


def runs_of(module, env):
    code = f"import examples.{module} as m; print(m.RUNS)"
    return subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True,
                          check=True).stdout.strip()


class RunsRootTest(unittest.TestCase):
    def test_default_is_runs_and_the_variable_moves_it(self):
        env = {k: v for k, v in os.environ.items() if k != "VGC_RUNS_ROOT"}
        for module in MODULES:
            with self.subTest(module=module):
                self.assertEqual(runs_of(module, env), str(ROOT / "runs"))
                self.assertEqual(runs_of(module, {**env, "VGC_RUNS_ROOT": "runs_campuscluster"}),
                                 str(ROOT / "runs_campuscluster"))


class CheckEnvironmentTest(unittest.TestCase):
    def test_server_env_prefers_the_server_on_the_client_port(self):
        commands = {"1": "ollama serve OLLAMA_HOST=127.0.0.1:5000 OLLAMA_NUM_PARALLEL=1",
                    "2": "ollama serve OLLAMA_HOST=127.0.0.1:6000 OLLAMA_NUM_PARALLEL=4"}

        def sh(*cmd, cwd=None):
            return "1\n2" if cmd[0] == "pgrep" else commands[cmd[-1]]

        with mock.patch.object(check_environment, "sh", sh):
            self.assertEqual(check_environment.server_env("http://127.0.0.1:6000")["OLLAMA_NUM_PARALLEL"], "4")
            self.assertEqual(check_environment.server_env("http://127.0.0.1:5000")["OLLAMA_NUM_PARALLEL"], "1")

    def test_gpu_lock_is_checked_with_nvidia_smi(self):
        lock = json.loads((ROOT / "environment.lock.json").read_text())
        lock["machine"] = {"gpu": "NVIDIA H100 80GB HBM3", "driver": "1.0", "cuda": "13.0"}
        with tempfile.NamedTemporaryFile("w", suffix=".json", dir=ROOT, delete=False) as stream:
            json.dump(lock, stream)
        try:
            gpu = {"gpu": "NVIDIA H100 80GB HBM3", "driver": "2.0", "cuda": "13.0"}
            with mock.patch.object(check_environment, "gpu_info", lambda: gpu), \
                    mock.patch.object(check_environment, "sh", lambda *a, **k: None), \
                    mock.patch.object(check_environment, "get", mock.Mock(side_effect=OSError("offline"))), \
                    mock.patch("sys.stdout"), mock.patch("sys.stderr"):
                self.assertEqual(check_environment.main(["--lock", Path(stream.name).name]), 1)
                printed = "".join(str(c) for c in sys.stdout.write.call_args_list)
            self.assertIn("BAD driver: 2.0", printed)
            self.assertIn("ok  gpu: NVIDIA H100 80GB HBM3", printed)
        finally:
            os.unlink(stream.name)

    def test_mixed_gpu_lock_accepts_any_listed_type(self):
        lock = json.loads((ROOT / "environment.lock.json").read_text())
        lock["machine"] = {"gpu_any_of": ["H100", "A100"]}
        with tempfile.NamedTemporaryFile("w", suffix=".json", dir=ROOT, delete=False) as stream:
            json.dump(lock, stream)
        try:
            for gpu, verdict in (("NVIDIA A100-SXM4-80GB", "ok  gpu"), ("Tesla T4", "BAD gpu")):
                with mock.patch.object(check_environment, "gpu_info", lambda: {"gpu": gpu}), \
                        mock.patch.object(check_environment, "sh", lambda *a, **k: None), \
                        mock.patch.object(check_environment, "get", mock.Mock(side_effect=OSError("offline"))), \
                        mock.patch("sys.stdout"), mock.patch("sys.stderr"):
                    check_environment.main(["--lock", Path(stream.name).name])
                    printed = "".join(str(c) for c in sys.stdout.write.call_args_list)
                self.assertIn(f"{verdict}: {gpu}", printed)
        finally:
            os.unlink(stream.name)


class RepairTailTest(unittest.TestCase):
    def test_an_unfinished_last_line_is_cut(self):
        from examples.score_vgc import read_lines, repair_tail
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.jsonl"
            path.write_text('{"a": 1}\n{"a": 2}\n{"a"')
            with mock.patch("sys.stdout"):
                repair_tail(path)
            self.assertEqual(read_lines(path), [{"a": 1}, {"a": 2}])
            repair_tail(path)  # a complete file is left alone
            self.assertEqual(path.read_text(), '{"a": 1}\n{"a": 2}\n')



class CheckpointTest(unittest.TestCase):
    def test_every_finished_row_is_in_the_checkpoint(self):
        import threading
        from examples import run_baselines
        from vgc.benchmarks import load_tasks

        class Client:
            def __init__(self):
                self._lock, self.records = threading.Lock(), []

            def complete(self, user, purpose, **kwargs):
                with self._lock:
                    self.records.append({"purpose": purpose, "status": 200, "usage": {}, "timing": {}})
                return "no call"

        tasks = load_tasks("rotbench_noisy", ROOT / "data")[:5]
        counts = {t.id: (1, 2) for t in tasks}
        with tempfile.TemporaryDirectory() as folder:
            checkpoint = Path(folder) / "none.rows.tmp"
            rows = run_baselines.run_condition(Client(), tasks, "rotbench_noisy", "none", {}, counts, 2,
                                               checkpoint=checkpoint)
            saved = [json.loads(line) for line in checkpoint.read_text().splitlines()]
        self.assertEqual([r["id"] for r in rows], [t.id for t in tasks])
        self.assertEqual(sorted(json.dumps(r, sort_keys=True) for r in saved),
                         sorted(json.dumps(r, sort_keys=True) for r in rows))


if __name__ == "__main__":
    unittest.main()
