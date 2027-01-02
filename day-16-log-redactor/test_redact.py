import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from redact import redact


class RedactorTests(unittest.TestCase):
    def test_redacts_identifiers_and_counts(self):
        clean, counts = redact("mail a@example.com ip 10.0.0.1 token=abc")
        self.assertNotIn("a@example.com", clean)
        self.assertNotIn("10.0.0.1", clean)
        self.assertNotIn("token=abc", clean)
        self.assertEqual(counts["email"], 1)
        self.assertEqual(counts["ipv4"], 1)
        self.assertEqual(counts["api_key"], 1)

    def test_bearer_is_redacted_as_one_value(self):
        clean, counts = redact("Authorization: Bearer abc.def/ghi")
        self.assertEqual(clean, "Authorization: <BEARER_TOKEN>")
        self.assertEqual(counts["bearer_token"], 1)

    def test_clean_text_is_unchanged(self):
        self.assertEqual(redact("status=ok\n")[0], "status=ok\n")

    def test_cli_writes_output_and_summary(self):
        root = Path(__file__).parent
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "clean.log"
            result = subprocess.run([sys.executable, str(root / "redact.py"), str(root / "example.log"), "--output", str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertNotIn("alice@example.com", output.read_text())
            self.assertIn('"total": 4', result.stderr)


if __name__ == "__main__":
    unittest.main()

