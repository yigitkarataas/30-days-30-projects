import unittest
from decimal import Decimal
from main import estimate


class BudgetTests(unittest.TestCase):
    def test_cached_input(self):
        w=[{'name':'a','model':'m','calls':1000,'input_tokens':1000,'cached_input_tokens':500,'output_tokens':100}]
        r={'m':{'input_per_million':2,'cached_per_million':1,'output_per_million':4}}
        self.assertEqual(Decimal(estimate(w,r,2)['total']),Decimal('1.9'))

    def test_invalid_cache(self):
        w=[{'name':'a','model':'m','calls':1,'input_tokens':1,'cached_input_tokens':2,'output_tokens':0}]
        with self.assertRaises(ValueError):
            estimate(w,{'m':{}},0)
