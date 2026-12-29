import json
from pathlib import Path
import tempfile
import unittest
from usage import summarize


class Usage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.log = self.root / "test.jsonl"

    def test_empty(self):
        self.assertEqual(sum(summarize(self.root)["tokens"].values()), 0)
        self.assertEqual(summarize(self.root / "missing")["turns"], 0)

    def test_dedup_and_filter(self):
        sample = Path(__file__).with_name("session.jsonl").read_text()
        self.log.write_text(sample * 2 + "broken\n")
        result = summarize(self.root)
        self.assertEqual(result["skipped"], 1)
        self.assertEqual(result["tokens"]["input_tokens"], 80)
        self.assertEqual(result["tools"], {"Read": 1})
        self.assertNotIn("example.txt", json.dumps(result))
        self.assertEqual(summarize(self.root, 1900000000)["turns"], 0)

    def test_missing_ids(self):
        self.log.write_text('{"type":"assistant","message":{"usage":{}}}\n' * 2)
        self.assertEqual(summarize(self.root)["turns"], 2)
