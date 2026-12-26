import unittest
from main import audit


class AuditorTests(unittest.TestCase):
    def test_slo_failure(self):
        rows = [{'endpoint':'api','latency_ms':10,'status':200}]*19 + [{'endpoint':'api','latency_ms':500,'status':503}]
        self.assertEqual(audit(rows)['api']['p95_ms'], 10)
        self.assertFalse(audit(rows)['api']['slo_pass'])

    def test_empty_and_invalid(self):
        self.assertEqual(audit([]), {})
        with self.assertRaises(ValueError):
            audit([], availability_target=2)
