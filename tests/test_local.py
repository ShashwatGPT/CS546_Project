"""Exercise the HTTP boundary without requiring a server or model download."""
import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from vgc import LocalChatClient, LocalToolCaller, ToolSchema, ToolSchemaAtomizer
from vgc.local import _NoRedirect
from vgc.validation import parse_json_reply


def response(text="Restored description.", finish="stop", usage=None):
    return io.BytesIO(json.dumps({"choices": [{"finish_reason": finish, "message": {"content": text}}],
                                  "usage": usage}).encode())


class LocalCallerTest(unittest.TestCase):
    def setUp(self):
        self.client = LocalChatClient("test-model", "http://localhost:11434/v1/")
        self.atomizer = ToolSchemaAtomizer(mask_kind_marker="<hidden:{kind}>")
        self.caller = LocalToolCaller(self.client, self.atomizer.marker)
        self.schema = ToolSchema({"name": "demo", "description": "Private original details go here."})
        self.atom = self.atomizer.atomize(self.schema)[0]

    @patch("vgc.local.urlopen")
    def test_regeneration_sends_only_masked_schema_without_tools_or_history(self, request):
        request.return_value = response(usage={"prompt_tokens": 12, "completion_tokens": 3, "total_tokens": 15})
        actual = self.caller.regenerate_closed_book(self.atomizer.mask(self.schema, [self.atom]), self.atom)
        self.assertEqual(actual, "Restored description.")
        http_request = request.call_args.args[0]
        payload = json.loads(http_request.data)
        self.assertEqual(http_request.full_url, "http://localhost:11434/v1/chat/completions")
        self.assertEqual(set(payload), {"model", "messages", "stream", "temperature", "max_tokens"})
        self.assertEqual(len(payload["messages"]), 2)
        self.assertIn("<hidden:description>", payload["messages"][1]["content"])
        self.assertNotIn("Private original details go here.", json.dumps(payload))
        self.assertEqual(self.client.records[0]["usage"]["total_tokens"], 15)
        self.assertEqual(self.caller.regenerations[0]["regenerated"], actual)

    @patch("vgc.local.urlopen")
    def test_structured_reply_parsed_and_invalid_json_rejected(self, request):
        schema = ToolSchema({"name": "demo", "parameters": {"default": "public"}})
        atom = self.atomizer.atomize(schema)[0]
        request.side_effect = [response('```json\n"public"\n```'), response("public")]
        masked = self.atomizer.mask(schema, [atom])
        self.assertEqual(self.caller.regenerate_closed_book(masked, atom), "public")
        with self.assertRaises(ValueError):
            self.caller.regenerate_closed_book(masked, atom)

    @patch("vgc.local.urlopen")
    def test_structured_reconstructions_require_the_requested_shape(self, request):
        schema = ToolSchema({"name": "demo", "parameters": {"properties": {
            "visibility": {"type": "string", "enum": ["public", "private"]}}}})
        atoms = self.atomizer.atomize(schema)
        for kind, reply in (("enum", "{}"), ("optional_property", "[]")):
            atom = next(atom for atom in atoms if atom.kind == kind)
            request.return_value = response(reply)
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                self.caller.regenerate_closed_book(self.atomizer.mask(schema, [atom]), atom)

    @patch("vgc.local.urlopen")
    def test_description_only_tool_calls_are_validated(self, request):
        request.side_effect = [response('{"name": "demo", "arguments": {}}'),
                               response('{"name": "other", "arguments": {}}'),
                               response('{"name": "demo", "arguments": {"invented": 1}}')]
        self.assertEqual(self.caller.call(self.schema, "help"), {"name": "demo", "arguments": {}})
        for _ in range(2):
            with self.assertRaises(ValueError):
                self.caller.call(self.schema, "help")

    @patch("vgc.local.urlopen")
    def test_errors_and_truncated_responses_are_not_scored(self, request):
        failures = [URLError("offline"), HTTPError("http://localhost", 404, "no model", {}, None),
                    response("partial", finish="length"), io.BytesIO(b"not json"),
                    io.BytesIO(b'{"choices": []}'), response("")]
        for failure in failures:
            with self.subTest(failure=failure):
                request.side_effect = failure if isinstance(failure, Exception) else None
                request.return_value = failure
                with self.assertRaises(RuntimeError):
                    self.client.complete("prompt")

    @patch("vgc.local.urlopen")
    def test_usage_missing_is_not_fabricated_and_secrets_are_not_logged(self, request):
        request.return_value = response()
        client = LocalChatClient("test", api_key="secret-test-key")
        client.complete("hello")
        self.assertIsNone(client.records[0]["usage"])
        self.assertNotIn("secret-test-key", json.dumps(client.records))

    def test_distinct_inference_settings_have_distinct_cache_identity(self):
        self.assertNotEqual(self.client.name, LocalChatClient("test-model", temperature=0.5).name)
        self.assertNotEqual(self.client.name, LocalChatClient("test-model", "http://localhost:8000/v1").name)
        self.assertNotEqual(self.client.name, LocalChatClient("test-model", reasoning_effort="none").name)
        with self.assertRaises(ValueError):
            LocalChatClient("test", "file:///tmp/model")

    @patch("vgc.local.urlopen")
    def test_thinking_control_is_sent_only_when_configured(self, request):
        for effort in (None, "none", "low"):
            with self.subTest(effort=effort):
                request.return_value = response()
                client = LocalChatClient("judge-model", reasoning_effort=effort)
                client.complete("Score this", purpose="semantic_judge")
                payload = json.loads(request.call_args.args[0].data)
                if effort is None:
                    self.assertNotIn("reasoning_effort", payload)
                else:
                    self.assertEqual(payload["reasoning_effort"], effort)
                self.assertEqual(client.records[0]["reasoning_effort"], effort)


class LocalBoundaryTest(unittest.TestCase):
    def test_ambiguous_nonfinite_or_incomplete_json_is_rejected(self):
        for raw in ('{"score":0,"score":1}', '1e999', '[NaN]', '```json\n{}', '{}\n```'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_json_reply(raw)

    def test_invalid_client_settings_are_rejected(self):
        for settings in ({"timeout": float("nan")}, {"timeout": float("inf")}, {"max_tokens": True},
                         {"max_tokens": 1.5}, {"temperature": True}, {"api_key": "secret\nvalue"},
                         {"base_url": "http://localhost:99999/v1"}, {"base_url": "http://local\nhost/v1"}):
            with self.subTest(settings=list(settings)), self.assertRaises(ValueError):
                LocalChatClient("test", **settings)

    @patch("vgc.local.urlopen", side_effect=URLError("offline"))
    def test_failed_network_requests_are_recorded(self, request):
        client = LocalChatClient("test")
        with self.assertRaises(RuntimeError):
            client.complete("prompt")
        self.assertEqual(len(client.records), 1)
        self.assertEqual(client.records[0]["status"], "failed")
        self.assertIsNone(client.records[0]["usage"])

    def test_redirect_handler_never_forwards_a_request(self):
        self.assertIsNone(_NoRedirect().redirect_request(None, None, 307, "redirect", {}, "https://other.example"))

    @patch("vgc.local.urlopen", return_value=io.BytesIO(b'{"choices":[],"choices":[]}'))
    def test_transport_rejects_duplicate_response_keys(self, request):
        client = LocalChatClient("test")
        with self.assertRaisesRegex(RuntimeError, "invalid JSON"):
            client.complete("prompt")


if __name__ == "__main__":
    unittest.main()
