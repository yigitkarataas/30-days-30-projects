import unittest
from main import backtest


class BacktestTests(unittest.TestCase):
    def test_no_future_leakage(self):
        result = backtest([2,4,6,8,10],2)
        self.assertEqual(result['metrics']['moving_average']['forecasts'], [3,5,7])
        self.assertEqual(result['best_mae'],'last_value')

    def test_zero_denominator(self):
        self.assertIsNone(backtest([0,0,0],2)['metrics']['last_value']['wape'])
