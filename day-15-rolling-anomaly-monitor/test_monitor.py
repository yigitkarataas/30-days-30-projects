import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from monitor import detect, load


class MonitorTests(unittest.TestCase):
    def test_detects_spike_against_history(self):
        rows = [("a", 10), ("b", 11), ("c", 10), ("d", 60)]
        findings = detect(rows, window=3, threshold=3)
        self.assertEqual([item["index"] for item in findings], [3])
        self.assertEqual(findings[0]["baseline"], 10)

    def test_constant_history_does_not_flag_same_value(self):
        self.assertEqual(detect([("a", 5), ("b", 5), ("c", 5)], 2, 3), [])

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            detect([("a", 1), ("b", 2)], 1, 3)
        with self.assertRaises(ValueError):
            detect([("a", 1), ("b", 2)], 2, 0)

    def test_cli_returns_nonzero_when_anomaly_exists(self):
        root = Path(__file__).parent
        result = subprocess.run([sys.executable, str(root / "monitor.py"), str(root / "example.csv")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["anomalies"][0]["timestamp"], "2027-01-01T13:00")


if __name__ == "__main__":
    unittest.main()

