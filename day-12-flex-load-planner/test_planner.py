from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from planner import plan


EXAMPLE = Path(__file__).with_name("example.json")


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.example = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_plan_and_cost(self):
        result = plan(self.example)
        self.assertEqual(result["schedule"], [
            {"id": "pump", "start_slot": 1, "stop_slot": 2},
            {"id": "water_heater", "start_slot": 2, "stop_slot": 4},
        ])
        self.assertEqual(result["baseline_cost"], "0.2340")
        self.assertEqual(result["incremental_cost"], "0.1980")
        self.assertEqual(result["total_cost"], "0.4320")
        self.assertEqual(result["incremental_grid_watt_minutes"], 45000)
        self.assertEqual(result["peak_grid_import_w"], 1100)

    def test_chronological_tiebreak_is_independent_of_input_order(self):
        for slot in self.example["slots"]:
            slot["price_cents_per_kwh"] = 0
        self.example["jobs"][1]["earliest_slot"] = 0
        self.assertEqual(plan(self.example)["schedule"], [
            {"id": "pump", "start_slot": 0, "stop_slot": 1},
            {"id": "water_heater", "start_slot": 1, "stop_slot": 3},
        ])
        before = plan(self.example)
        self.example["jobs"].reverse()
        self.assertEqual(plan(self.example), before)

    def test_zero_import_cap_allows_a_solar_powered_job(self):
        self.example["grid_cap_w"] = 0
        for slot in self.example["slots"]:
            slot.update(baseline_w=0, solar_w=1200)
        result = plan(self.example)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["grid_import_w_by_slot"], [0] * 6)

    def test_baseline_over_cap_is_infeasible(self):
        self.example["grid_cap_w"] = 500
        self.assertEqual(plan(self.example)["reason"], "baseline exceeds the grid cap")

    def test_tight_overlapping_windows_are_infeasible(self):
        self.example["jobs"][0]["end_before_slot"] = 2
        self.example["jobs"][1]["end_before_slot"] = 2
        self.assertEqual(plan(self.example)["status"], "infeasible")

    def test_duplicate_ids_are_rejected(self):
        self.example["jobs"][1]["id"] = self.example["jobs"][0]["id"]
        with self.assertRaisesRegex(ValueError, "unique"):
            plan(self.example)

    def test_invalid_window_is_rejected(self):
        self.example["jobs"][0]["end_before_slot"] = 1
        with self.assertRaisesRegex(ValueError, "duration exceeds"):
            plan(self.example)

    def test_boolean_is_not_a_numeric_input(self):
        self.example["slot_minutes"] = True
        with self.assertRaisesRegex(ValueError, "slot_minutes"):
            plan(self.example)

    def test_matches_exhaustive_search_on_30_small_scenarios(self):
        rng = random.Random(20261227)
        for case in range(30):
            with self.subTest(case=case):
                prices = [rng.randrange(4) for _ in range(5)]
                solar = [rng.randrange(3) * 1000 for _ in prices]
                cap = rng.choice([1000, 2000, 3000])
                powers = [2000, 1000]
                slots = [
                    dict(baseline_w=1000, solar_w=s, price_cents_per_kwh=p)
                    for s, p in zip(solar, prices)
                ]
                jobs = [
                    dict(id=name, power_w=power, duration_slots=duration,
                         earliest_slot=0, end_before_slot=5)
                    for name, power, duration in zip("ab", powers, [2, 1])
                ]
                candidates = []
                for a, b in product(range(4), range(5)):
                    if a <= b < a + 2:
                        continue
                    usage = [1000 - s for s in solar]
                    usage[a] += powers[0]
                    usage[a + 1] += powers[0]
                    usage[b] += powers[1]
                    imports = [max(0, w) for w in usage]
                    if max(imports) <= cap:
                        cost = sum(w * p for w, p in zip(imports, prices))
                        candidates.append((cost, sorted([(a, "a"), (b, "b")])))
                result = plan(dict(slot_minutes=30, grid_cap_w=cap, slots=slots, jobs=jobs))
                if candidates:
                    cost, schedule = min(candidates)
                    self.assertEqual(result["total_cost"], f"{cost / 200_000:.4f}")
                    self.assertEqual([(s["start_slot"], s["id"]) for s in result["schedule"]],
                                     schedule)
                else:
                    self.assertEqual(result["status"], "infeasible")

    def test_cli_example(self):
        result = self.run_cli(EXAMPLE)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["total_cost"], "0.4320")

    def test_cli_infeasible_scenario(self):
        self.example["grid_cap_w"] = 0
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "infeasible.json"
            path.write_text(json.dumps(self.example), encoding="utf-8")
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["status"], "infeasible")

    def test_cli_malformed_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.json"
            path.write_text("{", encoding="utf-8")
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Error:", result.stderr)

    def run_cli(self, path):
        script = EXAMPLE.with_name("planner.py")
        return subprocess.run([sys.executable, str(script), str(path)],
                              text=True, capture_output=True)


if __name__ == "__main__":
    unittest.main()
