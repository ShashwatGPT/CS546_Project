"""Baseline compressors, benchmark scoring, the Ollama client and the runner, without a server or model download."""
import io
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from examples.run_baselines import ROOT, main as run_main
from examples.summarize_baselines import main as summarize_main
from vgc import OllamaChatClient, stats
from vgc.baselines import apply_table, conditions, descriptions, map_descriptions, parse_condition, truncate
from vgc.benchmarks import (ROTBENCH_FILES, bfcl_arguments, history_messages, load_tasks, messages, rotbench_action,
                            score, score_bfcl, score_metatool, score_rotbench, tool_block)

TOOL = {"name": "create_event", "description": "Creates an event. Does not send invites.",
        "parameters": {"type": "object", "required": ["title"], "properties": {
            "title": {"type": "string", "description": "Event title."},
            "where": {"type": "object", "description": "Place.",
                      "properties": {"city": {"type": "string", "description": "City name."}}},
            "tags": {"type": "array", "items": {"type": "string", "description": "One tag."}},
            "visibility": {"type": "string", "enum": ["public", "private"], "default": "public"}}}}


class WordTokenizer:
    def encode(self, text):
        self.words = text.split()
        return list(range(len(self.words)))

    def decode(self, ids):
        return " ".join(self.words[i] for i in ids)


def ollama(text="ok", done="stop"):
    return io.BytesIO(json.dumps({"message": {"content": text}, "done_reason": done, "prompt_eval_count": 40,
                                  "eval_count": 5, "total_duration": 9_000_000, "load_duration": 0,
                                  "prompt_eval_duration": 4_000_000, "eval_duration": 5_000_000}).encode())


class BaselineTest(unittest.TestCase):
    def test_conditions_parse_and_reject_unknown(self):
        self.assertEqual(conditions((0.5,)), ["none", "first@0.5", "last@0.5", "llmlingua2@0.5", "no_desc"])
        self.assertEqual(parse_condition("last@0.25"), ("last", 0.25))
        for bad in ("first", "middle@0.5", "first@1", "first@0"):
            with self.assertRaises(ValueError):
                parse_condition(bad)

    def test_truncation_keeps_first_or_last_share_and_at_least_one_token(self):
        tokenizer = WordTokenizer()
        text = "one two three four"
        self.assertEqual(truncate(text, 0.5, tokenizer, "first"), "one two")
        self.assertEqual(truncate(text, 0.5, tokenizer, "last"), "three four")
        self.assertEqual(truncate("single", 0.25, tokenizer), "single")

    def test_every_description_is_mapped_and_the_contract_is_untouched(self):
        self.assertEqual(descriptions(TOOL), ["Creates an event. Does not send invites.", "Event title.", "Place.",
                                              "City name.", "One tag."])
        out = map_descriptions(TOOL, lambda text: "")
        self.assertNotIn("description", json.dumps(out))
        self.assertEqual(out["parameters"]["required"], ["title"])
        self.assertEqual(out["parameters"]["properties"]["visibility"], TOOL["parameters"]["properties"]["visibility"])
        self.assertIn("description", TOOL)  # the input is not modified

    def test_precomputed_table_drives_compression(self):
        table = {"first@0.5": {t: t.upper() for t in descriptions(TOOL)}}
        self.assertEqual(apply_table(TOOL, "first@0.5", table)["description"], TOOL["description"].upper())
        self.assertEqual(apply_table(TOOL, "none", table), TOOL)
        self.assertNotIn("description", apply_table(TOOL, "no_desc", table))


class ScoringTest(unittest.TestCase):
    def test_metatool_accepts_json_or_bare_name_and_flags_unknown_tools(self):
        names = {"A", "B"}
        self.assertTrue(score_metatool('```json\n{"tool": "A"}\n```', "A", names)["selection"])
        bare = score_metatool("A", "A", names)
        self.assertTrue(bare["selection"])
        self.assertFalse(bare["parsed"])
        self.assertTrue(score_metatool('{"tool": "C"}', "A", names)["hallucinated"])

    def test_bfcl_ast_rules(self):
        expected = {"base": [10], "unit": ["units", ""], "name": ["New York"], "rate": [0.5]}
        props = {"base": {"type": "integer"}, "rate": {"type": "float"}}
        self.assertTrue(bfcl_arguments({"base": 10, "name": "new york", "rate": 0.5}, expected, props))
        self.assertTrue(bfcl_arguments({"base": 10, "name": "NewYork", "rate": 0.5, "unit": "Units"}, expected, props))
        self.assertFalse(bfcl_arguments({"base": 10.0, "name": "New York", "rate": 0.5}, expected, props))
        self.assertFalse(bfcl_arguments({"base": 10, "rate": 0.5}, expected, props))  # required value missing
        self.assertFalse(bfcl_arguments({"base": 10, "name": "New York", "rate": 0.5, "x": 1}, expected, props))
        self.assertFalse(bfcl_arguments({"base": True, "name": "New York", "rate": 0.5}, expected, props))
        nested = {"conditions": [[{"field": ["age"], "value": ["25"]}]]}
        self.assertTrue(bfcl_arguments({"conditions": [{"field": "age", "value": "25"}]}, nested, {}))

    def test_bfcl_selection_and_arguments_are_separate(self):
        gold = [{"f": {"x": [1]}}]
        functions = [{"name": "f", "parameters": {"properties": {"x": {"type": "integer"}}}}, {"name": "g"}]
        right = score_bfcl('[{"name": "f", "arguments": {"x": 1}}]', gold, functions)
        self.assertTrue(right["selection"] and right["arguments"])
        wrong_args = score_bfcl('{"name": "f", "arguments": {"x": 2}}', gold, functions)
        self.assertTrue(wrong_args["selection"])
        self.assertFalse(wrong_args["arguments"])
        self.assertFalse(score_bfcl('[{"name": "f", "arguments": {"x": 1}}, {"name": "g", "arguments": {}}]',
                                    gold, functions)["arguments"])
        self.assertFalse(score_bfcl("no call", gold, functions)["parsed"])

    def test_bfcl_failures_are_classified(self):
        gold = [{"f": {"x": [1], "y": ["", 2]}}]
        functions = [{"name": "f", "parameters": {"properties": {"x": {"type": "integer"}}}}, {"name": "g"}]
        kind = lambda reply: score_bfcl(reply, gold, functions)["arg_error"]
        self.assertIsNone(kind('[{"name": "f", "arguments": {"x": 1}}]'))
        self.assertEqual(kind('[{"name": "g", "arguments": {}}]'), "wrong_function")
        self.assertEqual(kind('[{"name": "f", "arguments": {"x": 1}}, {"name": "f", "arguments": {"x": 1}}]'), "call_count")
        self.assertEqual(kind('[{"name": "f", "arguments": {"x": 1, "z": 0}}]'), "unexpected_param")
        self.assertEqual(kind('[{"name": "f", "arguments": {"y": 2}}]'), "missing_param")
        self.assertEqual(kind('[{"name": "f", "arguments": {"x": 1, "y": 3}}]'), "wrong_value")
        self.assertEqual(kind("nothing"), "unparsed")

    def test_rotbench_follows_the_official_rules(self):
        answers = ['Thought:\nAction: search\nAction Input: {"q": "cats", "n": "None"}',
                   'Thought:\nAction: lookup\nAction Input: {"term": "cats"}']
        names = {"search", "lookup", "finish", "ask_to_user"}
        full = score_rotbench('Thought: go\nAction: search\nAction Input: {"q": "cats", "n": "5"} trailing', answers, names)
        self.assertEqual((full["ts"], full["pi"], full["cf"]), (True, True, True))
        keys = score_rotbench('Action: search\nAction Input: {"q": "dogs", "n": "5"}', answers, names)
        self.assertEqual((keys["ts"], keys["pi"], keys["cf"]), (True, True, False))
        empty = score_rotbench("Action: search\nAction Input: {}", answers, names)
        self.assertEqual((empty["ts"], empty["pi"], empty["cf"]), (False, False, False))
        finish = score_rotbench('Action: finish\nAction Input: {"answer": "anything"}',
                                ['Action: finish\nAction Input: {"answer": "x"}'], names)
        self.assertTrue(finish["cf"])
        self.assertEqual(rotbench_action("no action"), (None, None))


class DataTest(unittest.TestCase):
    def test_committed_samples_load_and_rotbench_prompts_are_rebuilt_exactly(self):
        data = ROOT / "data"
        self.assertEqual(len(load_tasks("metatool", data)), 1000)
        self.assertEqual(len(load_tasks("bfcl", data)), 600)
        raw = [item for name in ROTBENCH_FILES for item in json.loads((data / "rotbench" / name).read_text())]
        tasks = load_tasks("rotbench", data)
        self.assertEqual(len(tasks), len(raw))
        for task, item in zip(tasks, raw):
            self.assertEqual(messages(task, task.tools)[0], item["conversations"][0]["value"])
            self.assertEqual([m["content"] for m in history_messages(task)],
                             [t["value"] for t in item["conversations"][2:-1]])

    def test_rotbench_third_turn_carries_history(self):
        system = 'Tools: [{"name": "f", "description": "d", "parameters": {}}] End.'
        item = {"scenario": "TG", "conversations": [
            {"from": "system", "value": system}, {"from": "user", "value": "q"},
            {"from": "assistant", "value": "Action: f\nAction Input: {}"}, {"from": "function", "value": "err"},
            {"from": "assistant", "value": "Action: f\nAction Input: {\"a\": 1}"}, {"from": "function", "value": "ok"},
            {"from": "assistant", "value": ["Action: f\nAction Input: {\"a\": 2}"]}]}
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "rotbench").mkdir()
            (Path(folder) / "rotbench/third_turn_clean.json").write_text(json.dumps([item]))
            with patch("vgc.benchmarks.ROTBENCH_FILES", ("third_turn_clean.json",)):
                (task,) = load_tasks("rotbench", Path(folder))
        self.assertEqual((task.id, task.category, task.query), ("rotbench_t3_0", "turn3/TG", "q"))
        self.assertEqual([m["role"] for m in history_messages(task)], ["assistant", "tool", "assistant", "tool"])
        self.assertEqual(messages(task, task.tools)[0], system)
        self.assertTrue(score_rotbench('Action: f\nAction Input: {"a": 2}', task.gold, {"f"})["cf"])

    def test_rotbench_noisy_levels_are_a_separate_dataset(self):
        system = 'Tools: [{"name": "f", "description": "d", "parameters": {}}] End.'
        first = {"scenario": "TG", "conversations": [{"from": "system", "value": system}, {"from": "user", "value": "q"},
                                                     {"from": "assistant", "value": "Action: f\nAction Input: {}"}]}
        third = {"scenario": "RS", "conversations": first["conversations"][:2] + [
            {"from": "assistant", "value": "Action: f\nAction Input: {}"}, {"from": "function", "value": "err"},
            {"from": "assistant", "value": ["Action: f\nAction Input: {\"a\": 1}"]}]}
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "rotbench/noisy").mkdir(parents=True)
            (Path(folder) / "rotbench/noisy/first_turn_heavy.json").write_text(json.dumps([first, first]))
            (Path(folder) / "rotbench/noisy/third_turn_heavy.json").write_text(json.dumps([third]))
            files = ("noisy/first_turn_heavy.json", "noisy/third_turn_heavy.json")
            with patch("vgc.benchmarks.ROTBENCH_NOISY_FILES", files):
                tasks = load_tasks("rotbench_noisy", Path(folder))
        self.assertEqual([(t.id, t.dataset, t.category) for t in tasks],
                         [("rotbench_heavy_0", "rotbench_noisy", "heavy/TG"),
                          ("rotbench_heavy_1", "rotbench_noisy", "heavy/TG"),
                          ("rotbench_t3_heavy_0", "rotbench_noisy", "heavy/turn3/RS")])
        self.assertEqual(messages(tasks[2], tasks[2].tools)[0], system)
        self.assertEqual(len(history_messages(tasks[2])), 2)
        self.assertTrue(score(tasks[2], 'Action: f\nAction Input: {"a": 1}')["cf"])

    def test_precomputed_tables_cover_every_description(self):
        table = json.loads((ROOT / "data/baselines/compressed_text.json").read_text())
        for dataset in ("metatool", "bfcl", "rotbench"):
            for task in load_tasks(dataset, ROOT / "data", limit=20):
                for condition in conditions():
                    tools = [apply_table(t, condition, table) for t in task.tools]
                    self.assertLessEqual(len(tool_block(task, tools)), len(tool_block(task, task.tools)))


class OllamaClientTest(unittest.TestCase):
    @patch("vgc.local.urlopen")
    def test_native_request_options_usage_and_timing(self, request):
        request.return_value = ollama("hello")
        client = OllamaChatClient("m", "http://localhost:11434", num_ctx=4096, seed=3)
        self.assertEqual(client.complete("hi", system="sys", max_tokens=7), "hello")
        sent = request.call_args.args[0]
        payload = json.loads(sent.data)
        self.assertEqual(sent.full_url, "http://localhost:11434/api/chat")
        self.assertEqual(payload["options"], {"temperature": 0.0, "seed": 3, "num_ctx": 4096, "num_predict": 7})
        record = client.records[0]
        self.assertEqual(record["usage"], {"prompt_tokens": 40, "completion_tokens": 5})
        self.assertEqual(record["status"], "complete")
        self.assertNotIn("messages", record)

    @patch("vgc.local.urlopen")
    def test_truncated_reply_is_returned_and_marked(self, request):
        request.return_value = ollama("partial", done="length")
        client = OllamaChatClient("m")
        self.assertEqual(client.complete("hi"), "partial")
        self.assertEqual(client.records[0]["status"], "truncated")


class RunnerTest(unittest.TestCase):
    @patch("examples.run_baselines.server_info", return_value={})
    @patch("vgc.local.urlopen")
    def test_runner_writes_rows_resumes_and_summarizes(self, request, _info):
        request.side_effect = lambda *a, **k: ollama('{"tool": "ResearchHelper"}')
        with tempfile.TemporaryDirectory() as folder:
            argv = ["--model", "qwen-test", "--datasets", "metatool", "--conditions", "none", "no_desc",
                    "--limit", "3", "--workers", "2", "--out", folder]
            with patch("sys.stdout", io.StringIO()):
                self.assertEqual(run_main(argv), 0)
                calls = request.call_count
                self.assertEqual(run_main(argv), 0)  # finished files are skipped
                self.assertEqual(request.call_count, calls)
                self.assertEqual(summarize_main(["--runs", folder]), 0)
            rows = [json.loads(l) for l in (Path(folder) / "qwen-test/metatool/none.jsonl").read_text().splitlines()]
            self.assertEqual([r["id"] for r in rows], [t.id for t in load_tasks("metatool", ROOT / "data", 3)])
            self.assertEqual(rows[0]["server_prompt_tokens"], 40)
            summary = json.loads((Path(folder) / "summary.json").read_text())
            no_desc = next(r for r in summary if r["condition"] == "no_desc")
            self.assertGreater(no_desc["schema_saved"], 0.5)
            self.assertEqual(no_desc["repeat_aborted"], 0)


class AccuracyStatsTest(unittest.TestCase):
    def test_bootstrap_and_mcnemar(self):
        lo, hi = stats.bootstrap_ci([1.0] * 50 + [0.0] * 50)
        self.assertLess(lo, 0.5)
        self.assertGreater(hi, 0.5)
        self.assertEqual(stats.bootstrap_ci([1.0, 1.0]), (1.0, 1.0))
        self.assertEqual(stats.mcnemar(0, 0), 1.0)
        self.assertAlmostEqual(stats.mcnemar(0, 6), 2 / 64)

    def test_paired_interval_interpolation_and_frontier(self):
        lo, hi = stats.paired_delta_ci([1.0] * 50, [0.0] * 50, samples=200)
        self.assertEqual((lo, hi), (1.0, 1.0))
        lo, hi = stats.paired_delta_ci([1, 0] * 50, [0, 1] * 50, samples=500)
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)
        self.assertEqual(stats.interpolate([(0.0, 1.0), (0.5, 0.5)], 0.25), 0.75)
        self.assertIsNone(stats.interpolate([(0.0, 1.0), (0.5, 0.5)], 0.6))
        self.assertEqual(stats.pareto([(0, 1), (0.5, 0.9), (0.4, 0.8)]), [True, True, False])
        lo, hi = stats.spearman_ci(list(range(30)), list(range(30)), samples=100)
        self.assertAlmostEqual(lo, 1.0)
        self.assertAlmostEqual(hi, 1.0)

    def test_gold_tools(self):
        from types import SimpleNamespace
        from examples.summarize_vgc import gold_tools
        self.assertEqual(gold_tools(SimpleNamespace(dataset="metatool", gold="Weather")), {"Weather"})
        self.assertEqual(gold_tools(SimpleNamespace(dataset="bfcl", gold=[{"f": {}}, {"g": {}}])), {"f", "g"})
        self.assertEqual(gold_tools(SimpleNamespace(dataset="rotbench", gold=["Thought:\nAction: get_x\nAction Input: {}"])),
                         {"get_x"})
        self.assertIn("| a | b |", stats.to_markdown([{"a": 1, "b": 0.5}]))

    def test_rotbench_split_by_turn(self):
        from examples.summarize_baselines import by_turn

        def row(i, category, cf, tokens):
            return {"id": i, "category": category, "cf": cf, "ts": cf, "pi": cf, "schema_tokens": tokens,
                    "prompt_tokens": tokens + 10, "parsed": True, "hallucinated": False, "status": "complete",
                    "error": None, "wall_s": 1.0, "completion_tokens": 5}
        none = [row("a", "TG", True, 10), row("b", "turn3/TG", True, 10), row("c", "turn3/RS", False, 10)]
        cut = [row("a", "TG", True, 5), row("b", "turn3/TG", False, 5), row("c", "turn3/RS", False, 5)]
        out = by_turn({"m": {"rotbench": {"none": none, "first@0.5": cut}}})
        third = next(r for r in out if (r["condition"], r["turn"]) == ("first@0.5", "3"))
        self.assertEqual((third["n"], third["delta"], third["lost"]), (2, -0.5, 1))
        first = next(r for r in out if (r["condition"], r["turn"]) == ("first@0.5", "1"))
        self.assertEqual((first["n"], first["delta"], first["schema_saved"]), (1, 0.0, 0.5))


if __name__ == "__main__":
    unittest.main()


class PeakednessTest(unittest.TestCase):
    def test_statistics(self):
        from vgc.peakedness import close, edit_distance, name_prompt, normalize, peakedness
        self.assertEqual(edit_distance("kitten", "sitting"), 3)
        self.assertEqual(normalize("`Get_Weather`\nbecause..."), "getweather")
        self.assertTrue(close("getweather", "getweathers", 0.2))
        self.assertFalse(close("getweather", "fetchnews", 0.2))
        out = peakedness(["get_weather", "getWeather", "fetch_news", "weather"], "get_weather", "get_weather")
        self.assertEqual(out["peakedness"], 0.5)
        self.assertEqual(out["exact_name"], 0.5)
        self.assertEqual(out["distinct_names"], 3)
        self.assertNotIn("create_event", name_prompt(TOOL))


class VGCConditionTest(unittest.TestCase):
    def test_vgc_conditions_use_fingerprint_tables(self):
        from vgc import ToolSchema
        from vgc.baselines import vgc_conditions
        self.assertEqual(parse_condition("vgc@0.8"), ("vgc", 0.8))
        self.assertEqual(parse_condition("vgc@0"), ("vgc", 0.0))
        self.assertIn("vgc@0.8", vgc_conditions((0.8,)))
        self.assertEqual(parse_condition("vgc_text@0.9"), ("vgc_text", 0.9))
        self.assertEqual(vgc_conditions((0.8,)), ["vgc@0.8", "vgc_text@0.8"])
        from vgc.baselines import drop_conditions
        self.assertEqual(parse_condition("drop_enum"), ("drop", 0.0))
        self.assertIn("drop_default", drop_conditions())
        with self.assertRaises(ValueError):
            parse_condition("drop_name")
        table = {"drop_enum": {ToolSchema(TOOL).fingerprint(): {"name": "x"}}}
        self.assertEqual(apply_table(TOOL, "drop_enum", table), {"name": "x"})
        table = {"vgc@0.8": {ToolSchema(TOOL).fingerprint(): {"name": "create_event"}}}
        self.assertEqual(apply_table(TOOL, "vgc@0.8", table), {"name": "create_event"})

    @patch("vgc.local.urlopen")
    def test_regenerate_and_judge_phases(self, request):
        from argparse import Namespace
        from examples.score_vgc import atom_from, judge, regenerate
        from vgc import ToolSchema, ToolSchemaAtomizer
        tool = {"name": "f", "description": "Adds numbers.", "parameters": {"type": "object", "properties": {
            "mode": {"type": "string", "enum": ["fast", "exact"]}}, "required": ["mode"]}}
        atomizer = ToolSchemaAtomizer()
        replies = itertools.chain(['Adds numbers.'], itertools.repeat('not json'))
        request.side_effect = lambda *a, **k: ollama(next(replies))
        args = Namespace(model="m", judge_model="j", base_url="http://localhost:11434", max_tokens=64, timeout=5)
        regenerated = regenerate(tool, atomizer, args)
        values = [a["regenerated"] for a in regenerated["atoms"]]
        self.assertEqual(values[0], "Adds numbers.")
        self.assertTrue(len(values) > 1 and all(v is None for v in values[1:]))
        self.assertEqual(regenerated["regeneration_failures"], len(values) - 1)
        for row, atom in zip(regenerated["atoms"], atomizer.atomize(ToolSchema(tool))):
            self.assertEqual(atom_from(json.loads(json.dumps(row["atom"]))), atom)
        scored = judge(tool, json.loads(json.dumps(regenerated)), args)  # exact text match and unparsed enum: no judge call
        self.assertEqual([s["score"] for s in scored["scores"]], [1.0] + [0.0] * (len(values) - 1))
        self.assertEqual(scored["usage"]["requests"], 0)

    def test_text_only_variant_keeps_the_call_contract(self):
        from vgc import ToolSchema, ToolSchemaAtomizer, deletions_at
        from vgc.baselines import VGC_TEXT_KINDS
        tool = {"name": "f", "description": "Adds numbers.", "parameters": {"type": "object", "properties": {
            "mode": {"type": "string", "description": "How to add.", "enum": ["fast", "exact"]}}, "required": ["mode"]}}
        atomizer = ToolSchemaAtomizer()
        schema = ToolSchema(tool)
        scores = {atom: 1.0 for atom in atomizer.atomize(schema)}
        text = [a for a in scores if a.kind in VGC_TEXT_KINDS]
        full = atomizer.delete(schema, deletions_at(scores, 0.9)).to_dict()
        kept = atomizer.delete(schema, deletions_at(scores, 0.9, text)).to_dict()
        self.assertNotIn("description", kept)
        self.assertEqual(kept["parameters"]["properties"]["mode"], {"type": "string", "enum": ["fast", "exact"]})
        self.assertNotEqual(full, kept)
