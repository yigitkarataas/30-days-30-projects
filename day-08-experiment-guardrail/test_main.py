import unittest
from main import compare


class ExperimentTests(unittest.TestCase):
    def test_signal(self):
        self.assertEqual(compare({'success':1000,'n':10000},{'success':1200,'n':10000})['decision'],'consider_rollout')

    def test_sparse(self):
        self.assertEqual(compare({'success':0,'n':10},{'success':0,'n':10})['decision'],'inconclusive')
