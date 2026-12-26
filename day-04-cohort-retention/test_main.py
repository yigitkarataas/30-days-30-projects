import unittest
from main import retention


class CohortTests(unittest.TestCase):
    def test_dedup_and_gaps(self):
        events = [{'user':'a','date':'2026-01-01'}, {'user':'b','date':'2026-01-15'},
                  {'user':'a','date':'2026-03-01'}, {'user':'a','date':'2026-03-02'}]
        self.assertEqual(retention(events,'2026-03-31')['2026-01'], {'size':2,'retention':[1,.0,.5]})

    def test_future(self):
        with self.assertRaises(ValueError):
            retention([{'user':'a','date':'2026-03-20'}],'2026-03-01')
