"""drop_failed_rows --keep, and Ollama's HTTP error reason kept in the row's error."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from examples import drop_failed_rows
from vgc import OllamaChatClient

REPEAT = "Ollama returned HTTP 500; check the server and model name (prediction aborted, token repeat limit reached)"


class DropFailedRowsTest(unittest.TestCase):
    def run_tool(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return drop_failed_rows.main([str(a) for a in args])

    def test_keep(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "c.jsonl"
            rows = [{"id": "a", "error": None}, {"id": "b", "error": REPEAT},
                    {"id": "c", "error": "Ollama returned HTTP 500; check the server and model name"}]
            path.write_text("".join(json.dumps(r) + "\n" for r in rows))
            self.assertEqual(self.run_tool("--check", "--keep", "token repeat limit reached", path), 1)
            self.assertEqual(self.run_tool("--keep", "token repeat limit reached", path), 0)
            self.assertEqual([json.loads(l)["id"] for l in path.read_text().splitlines()], ["a", "b"])
            self.assertEqual(self.run_tool("--check", "--keep", "token repeat limit reached", path), 0)
            self.assertEqual(self.run_tool("--check", path), 1)


class OllamaErrorTest(unittest.TestCase):
    @patch("vgc.local.urlopen")
    def test_reason_kept(self, request):
        body = io.BytesIO(b'{"error":"prediction aborted, token repeat limit reached"}')
        request.side_effect = HTTPError("http://localhost/api/chat", 500, "error", {}, body)
        client = OllamaChatClient("m", "http://localhost:11434")
        with self.assertRaises(RuntimeError) as caught:
            client.complete("prompt")
        self.assertEqual(str(caught.exception), REPEAT)
        request.side_effect = HTTPError("http://localhost/api/chat", 500, "error", {}, io.BytesIO(b"not json"))
        with self.assertRaises(RuntimeError) as caught:
            client.complete("prompt")
        self.assertEqual(str(caught.exception), "Ollama returned HTTP 500; check the server and model name")


if __name__ == "__main__":
    unittest.main()
