import unittest
from main import balance


class BalanceTests(unittest.TestCase):
    def test_storage(self):
        row = {'zone':'a','inflow_m3':100,'billed_m3':70,'authorized_unbilled_m3':10,'storage_change_m3':5}
        self.assertEqual(balance([row],10)['a']['unaccounted_m3'],15)
        self.assertEqual(balance([row],10)['a']['flag'],'investigate_loss')

    def test_negative(self):
        row = {'zone':'a','inflow_m3':10,'billed_m3':12,'authorized_unbilled_m3':0,'storage_change_m3':0}
        self.assertEqual(balance([row])['a']['flag'],'negative_balance')
