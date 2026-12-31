import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from drift import compare, infer


class DriftTests(unittest.TestCase):
    def test_added_field_is_non_breaking(self):
        result = compare({"id": ["integer"]}, {"id": ["integer"], "region": ["string"]})
        self.assertFalse(result["breaking"])
        self.assertEqual(result["changes"][0]["change"], "added")

    def test_removed_and_type_changed_are_breaking(self):
        result = compare({"id": ["integer"], "score": ["number"], "old": ["string"]},
                         {"id": ["integer"], "score": ["string"]})
        self.assertTrue(result["breaking"])
        self.assertEqual({item["change"] for item in result["changes"]}, {"removed", "type_changed"})

    def test_null_and_multiple_types_are_visible(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.jsonl"
            path.write_text('{"x": null}\n{"x": 1}\n', encoding="utf-8")
            self.assertEqual(infer(path)["x"], ["integer", "null"])

    def test_cli_reports_breaking_exit(self):
        root = Path(__file__).parent
        result = subprocess.run([sys.executable, str(root / "drift.py"), str(root / "before.jsonl"), str(root / "after.jsonl")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["breaking"])
        self.assertEqual(payload["changes"][0]["field"], "region")


if __name__ == "__main__":
    unittest.main()

