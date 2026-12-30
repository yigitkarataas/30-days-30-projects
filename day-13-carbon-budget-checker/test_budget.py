import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from budget import assess, load_rows


class BudgetTests(unittest.TestCase):
    def test_emissions_and_budget_boundary(self):
        rows = [{"interval": "a", "kwh": 2, "factor": 500}]
        result = assess(rows, 1.0)
        self.assertEqual(result["emissions_kg"], 1.0)
        self.assertTrue(result["within_budget"])
        self.assertEqual(result["remaining_kg"], 0.0)

    def test_over_budget(self):
        result = assess([{ "interval": "a", "kwh": 3, "factor": 500}], 1.0)
        self.assertFalse(result["within_budget"])
        self.assertEqual(result["remaining_kg"], -0.5)

    def test_csv_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("interval,kwh,emission_factor_g_per_kwh\na,-1,400\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "non-negative"):
                load_rows(path)

    def test_cli_exit_and_json(self):
        root = Path(__file__).parent
        result = subprocess.run([sys.executable, str(root / "budget.py"), str(root / "example.csv"), "--budget-kg", "2.5"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["emissions_kg"], 2.46)
        self.assertEqual(len(payload["intervals"]), 3)


if __name__ == "__main__":
    unittest.main()

