import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from examples.run_metatool import ROOT, main, usage_summary, write_result
from tests.test_local import response
from vgc import HYPERPARAMETERS, ToolSchemaAtomizer, load_metatool


class MetaToolTest(unittest.TestCase):
    def setUp(self):
        # Developer shell settings must not select models or supply credentials in tests.
        environment = {key: value for key, value in os.environ.items() if not key.startswith("VGC_")}
        self.environment = patch.dict(os.environ, environment, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_sample_is_real_reproducible_and_description_only(self):
        sample = ROOT / "data/metatool/sample_25.json"
        metadata = json.loads((sample.parent / "provenance.json").read_text())
        self.assertEqual(hashlib.sha256(sample.read_bytes()).hexdigest(), metadata["sample_sha256"])
        tools = load_metatool(sample)
        self.assertEqual(len(tools), 25)
        self.assertTrue(all(set(s.to_dict()) == {"name", "description"} for s in tools))
        for schema in tools:
            self.assertTrue(all(a.kind.startswith("description") for a in ToolSchemaAtomizer().atomize(schema)))
        first = [s.name for s in load_metatool(sample, limit=5, seed=4)]
        self.assertEqual(first, [s.name for s in load_metatool(sample, limit=5, seed=4)])
        self.assertNotEqual(first, [s.name for s in load_metatool(sample, limit=5, seed=5)])

    def test_invalid_catalogs_and_limits_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            for content in ([], {}, {"tool": {}}, {"tool": ""}, {"": "description"}):
                path.write_text(json.dumps(content))
                with self.subTest(content=content), self.assertRaises(ValueError):
                    load_metatool(path)
            path.write_text('{"tool": "description"}')
            for limit in (0, -1, True, 1.5):
                with self.assertRaises(ValueError):
                    load_metatool(path, limit)

    @patch("vgc.local.urlopen", side_effect=AssertionError("No network in dry run"))
    def test_dry_run_needs_no_model_or_server(self, request):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(["--dry-run", "--limit", "2"]), 0)
        self.assertIn("2 tools", output.getvalue())
        request.assert_not_called()

    @patch("vgc.local.urlopen")
    def test_complete_runner_saves_scores_traces_usage_and_sweep(self, request):
        request.side_effect = [response("Reconstructed text", usage={"prompt_tokens": 20, "completion_tokens": 3, "total_tokens": 23}),
                               response('{"score": 0.8, "reason": "Most claims preserved."}')]
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "catalog.json", Path(folder) / "result.json"
            path.write_text('{"demo": "Original description."}')
            with contextlib.redirect_stdout(io.StringIO()):
                code = main(["--data", str(path), "--output", str(output), "--model", "test",
                             "--taus", "0.9", "0.7"])
            self.assertEqual(code, 0)
            result = json.loads(output.read_text())
        self.assertEqual(request.call_count, 2)  # no new inference for another threshold
        payloads = [json.loads(call.args[0].data) for call in request.call_args_list]
        self.assertEqual(payloads[0]["model"], "test")
        self.assertNotIn("reasoning_effort", payloads[0])
        self.assertEqual(payloads[1]["model"], HYPERPARAMETERS.local_judge_model)
        self.assertEqual(payloads[1]["reasoning_effort"], "none")
        self.assertEqual(result["settings"]["judge_model"], HYPERPARAMETERS.local_judge_model)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["format_version"], 2)
        self.assertEqual(result["input_sha256"], hashlib.sha256(b'{"demo": "Original description."}').hexdigest())
        self.assertEqual(result["implementation_sha256"]["vgc/local.py"],
                         hashlib.sha256((ROOT / "vgc/local.py").read_bytes()).hexdigest())
        self.assertIn("description", result["tools"][0]["compressed"]["0.9"])
        self.assertNotIn("description", result["tools"][0]["compressed"]["0.7"])
        self.assertEqual(result["regenerations"][0]["regenerated"], "Reconstructed text")
        self.assertEqual(result["semantic_evaluations"][0]["score"], 0.8)
        self.assertEqual(result["usage"]["regeneration"]["total_tokens"], 23)
        self.assertIsNone(result["usage"]["judge"]["total_tokens"])

    @patch("vgc.local.urlopen")
    def test_failed_judge_saves_partial_trace(self, request):
        request.side_effect = [response("Reconstructed text"), response("not a score")]
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "catalog.json", Path(folder) / "result.json"
            path.write_text('{"demo": "Original description."}')
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = main(["--data", str(path), "--output", str(output), "--model", "test"])
            self.assertEqual(code, 1)
            result = json.loads(output.read_text())
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["current_tool"], "demo")
        self.assertEqual(result["judge_requests"][0]["reply"], "not a score")

    def test_usage_distinguishes_missing_counts_from_zero(self):
        self.assertIsNone(usage_summary([{"usage": None}])["total_tokens"])
        self.assertEqual(usage_summary([{"usage": {"total_tokens": 0}}])["total_tokens"], 0)

    def test_usage_subtotals_are_not_reported_as_complete_totals(self):
        summary = usage_summary([{"usage": {"total_tokens": 20}}, {"usage": None, "status": "failed"}])
        self.assertIsNone(summary["total_tokens"])
        self.assertEqual(summary["reported_total_tokens"], 20)
        self.assertEqual(summary["requests"], 2)
        self.assertEqual(summary["failed_requests"], 1)
        for count in (True, -1, 1.5):
            self.assertIsNone(usage_summary([{"usage": {"total_tokens": count}}])["total_tokens"])

    @patch("vgc.local.urlopen")
    def test_generator_credentials_are_not_forwarded_to_another_judge_endpoint(self, request):
        request.side_effect = [response("Reconstructed text"), response('{"score":0.8,"reason":"Partial."}')]
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "data.json", Path(folder) / "out.json"
            path.write_text('{"demo":"Original description."}')
            with patch.dict("os.environ", {"VGC_API_KEY": "generator-secret"}), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--data", str(path), "--output", str(output), "--model", "test",
                                       "--judge-base-url", "http://other.example/v1"]), 0)
            self.assertNotIn("generator-secret", output.read_text())
        self.assertEqual(request.call_args_list[0].args[0].get_header("Authorization"), "Bearer generator-secret")
        self.assertIsNone(request.call_args_list[1].args[0].get_header("Authorization"))

    @patch("vgc.local.urlopen")
    def test_existing_output_and_unwritable_destination_fail_before_inference(self, request):
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "data.json", Path(folder) / "out.json"
            path.write_text('{"demo":"Description."}')
            output.write_text("existing report")
            for destination in (output, output / "nested.json"):
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    main(["--data", str(path), "--output", str(destination), "--model", "test"])
            self.assertEqual(output.read_text(), "existing report")
        request.assert_not_called()

    def test_atomic_write_preserves_previous_report_on_failure_and_cleans_temporary(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "out.json"
            output.write_text('{"previous":true}')
            unrelated = Path(str(output) + ".tmp")
            unrelated.write_text("unrelated file")
            with patch("pathlib.Path.replace", side_effect=OSError("disk error")), self.assertRaises(OSError):
                write_result(output, {"new": True})
            self.assertEqual(output.read_text(), '{"previous":true}')
            self.assertEqual(unrelated.read_text(), "unrelated file")
            self.assertEqual(sorted(p.name for p in Path(folder).iterdir()), ["out.json", "out.json.tmp"])

    @patch("vgc.local.urlopen")
    def test_save_failure_retains_the_original_error(self, request):
        request.side_effect = [response("Reconstructed text"), response("invalid judge JSON")]
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "data.json", Path(folder) / "out.json"
            path.write_text('{"demo":"Original description."}')
            with patch("examples.run_metatool.write_result", side_effect=[None, OSError("disk full")]), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                code = main(["--data", str(path), "--output", str(output), "--model", "test"])
        self.assertEqual(code, 1)
        self.assertIn("Expecting value", errors.getvalue())
        self.assertIn("Could not save", errors.getvalue())

    def test_duplicate_catalog_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "catalog.json"
            path.write_text('{"demo":"First.","demo":"Second."}')
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_metatool(path)

    @patch("vgc.local.urlopen")
    def test_empty_judge_configuration_fails_instead_of_using_the_generator(self, request):
        for option in ("--judge-model", "--judge-base-url"):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(["--model", "generator", option, ""])
        request.assert_not_called()

    @patch("vgc.local.urlopen")
    def test_duplicate_thresholds_do_not_duplicate_report_rows(self, request):
        request.return_value = response("Original description.")  # exact match needs no judge call
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "data.json", Path(folder) / "out.json"
            path.write_text('{"demo":"Original description."}')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--data", str(path), "--output", str(output), "--model", "test",
                                       "--taus", "0.5", "0.5"]), 0)
            result = json.loads(output.read_text())
        self.assertEqual(result["settings"]["taus"], [.5])
        self.assertEqual(len(result["sweep"]), 1)
        self.assertEqual(request.call_count, 1)

    @patch("vgc.local.urlopen")
    def test_judge_override_routes_to_its_own_model_and_endpoint(self, request):
        request.side_effect = [response("Reconstructed text"), response('{"score": 0.8, "reason": "Partial."}')]
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "catalog.json", Path(folder) / "result.json"
            path.write_text('{"demo": "Original description."}')
            with contextlib.redirect_stdout(io.StringIO()):
                code = main(["--data", str(path), "--output", str(output), "--model", "generator",
                             "--judge-model", "custom-judge", "--judge-base-url", "http://localhost:8000/v1",
                             "--judge-reasoning-effort", "default"])
            self.assertEqual(code, 0)
            result = json.loads(output.read_text())
        judge_request = request.call_args_list[1].args[0]
        self.assertEqual(judge_request.full_url, "http://localhost:8000/v1/chat/completions")
        self.assertEqual(json.loads(judge_request.data)["model"], "custom-judge")
        self.assertNotIn("reasoning_effort", json.loads(judge_request.data))
        self.assertEqual(result["settings"]["judge_model"], "custom-judge")
        self.assertIsNone(result["settings"]["judge_reasoning_effort"])


if __name__ == "__main__":
    unittest.main()
