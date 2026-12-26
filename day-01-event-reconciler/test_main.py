import unittest
from main import reconcile


class ReconcileTests(unittest.TestCase):
    def test_mismatch(self):
        self.assertEqual(reconcile([{'id':'a'}, {'id':'b','n':2}, {'id':'c'}],
                                   [{'id':'b','n':3}, {'id':'d'}, {'id':'c'}]),
                         {'missing':['a'], 'unexpected':['d'], 'changed':['b'], 'matched':1})

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            reconcile([{'id':'a'}, {'id':'a'}], [])
