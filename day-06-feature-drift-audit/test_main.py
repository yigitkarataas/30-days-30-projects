import unittest
from main import drift


class DriftTests(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(drift(['a','b'], ['b','a'])['psi'], 0)

    def test_novel(self):
        result = drift(['a']*100,['b']*100)
        self.assertTrue(result['flagged'])
        self.assertEqual(result['novel_categories'],['b'])
