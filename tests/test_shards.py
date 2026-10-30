import json
from pathlib import Path
import tempfile
import unittest

from vgc import shards


class ShardsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_key_in_two_shards_is_refused(self):
        (self.folder / "t.json").write_text(json.dumps({"vgc@0.8": {"a": 1}}))
        (self.folder / "t2.json").write_text(json.dumps({"vgc@0.8": {"b": 2}}))
        with self.assertRaisesRegex(ValueError, "vgc@0.8 is in both t.json and t2.json"):
            shards.load(self.folder, "t")
        with self.assertRaises(ValueError):
            shards.write(self.folder, "t", {"other": {}})

    def test_a_dataset_condition_in_two_count_shards_is_refused(self):
        (self.folder / "c.json").write_text(json.dumps({"bfcl": {"x": {"1": [1, 2]}}}))
        (self.folder / "c2.json").write_text(json.dumps({"bfcl": {"x": {"1": [1, 2]}}, "metatool": {"x": {}}}))
        with self.assertRaisesRegex(ValueError, "bfcl/x is in both"):
            shards.load(self.folder, "c", depth=2)

    def test_new_keys_roll_over_to_the_next_shard_and_old_shards_keep_their_bytes(self):
        big = {"fp": "x" * 100}
        shards.write(self.folder, "t", {"a": big, "b": big}, limit=250)  # ~120 bytes each: both fit
        self.assertEqual([p.name for p in shards.paths(self.folder, "t")], ["t.json"])
        before = (self.folder / "t.json").read_bytes()
        written = shards.write(self.folder, "t", {"a": big, "c": big, "d": big}, limit=250)
        self.assertEqual([p.name for p in written], ["t2.json"])  # a unchanged: t.json is not rewritten
        self.assertEqual((self.folder / "t.json").read_bytes(), before)
        shards.write(self.folder, "t", {"e": big}, limit=250)
        self.assertEqual([p.name for p in shards.paths(self.folder, "t")], ["t.json", "t2.json", "t3.json"])
        self.assertEqual(set(json.loads((self.folder / "t2.json").read_text())), {"c", "d"})
        self.assertEqual(shards.load(self.folder, "t"), {k: big for k in "abcde"})

    def test_an_existing_key_is_updated_in_its_own_shard(self):
        (self.folder / "c.json").write_text(json.dumps({"bfcl": {"x": {"1": [1]}}}) + "\n")
        (self.folder / "c2.json").write_text(json.dumps({"bfcl": {"y": {"1": [2]}}}) + "\n")
        shards.write(self.folder, "c", {"bfcl": {"y": {"1": [2], "2": [3]}, "z": {}}}, depth=2)
        self.assertEqual(json.loads((self.folder / "c.json").read_text()), {"bfcl": {"x": {"1": [1]}}})
        self.assertEqual(json.loads((self.folder / "c2.json").read_text()),
                         {"bfcl": {"y": {"1": [2], "2": [3]}, "z": {}}})

    def test_shard_order_is_numeric(self):
        for name in ("t.json", "t2.json", "t10.json", "t1.json", "t_old.json"):
            (self.folder / name).write_text("{}")
        self.assertEqual([p.name for p in shards.paths(self.folder, "t")], ["t.json", "t2.json", "t10.json"])


if __name__ == "__main__":
    unittest.main()
