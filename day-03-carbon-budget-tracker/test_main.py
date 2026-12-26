import unittest
from main import inventory


class InventoryTests(unittest.TestCase):
    def test_factors(self):
        data = [{'site':'a','region':'r','kwh':100}, {'site':'a','region':'r','kwh':50}]
        answer = inventory(data, {'r':.4}, 50)
        self.assertEqual(answer['total_kgco2e'], 60)
        self.assertTrue(answer['over_budget'])

    def test_no_assumed_factor(self):
        with self.assertRaises(KeyError):
            inventory([{'site':'a','region':'x','kwh':1}], {}, 0)
