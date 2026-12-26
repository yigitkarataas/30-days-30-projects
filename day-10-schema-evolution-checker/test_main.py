import unittest
from main import check


class SchemaTests(unittest.TestCase):
    def test_breaking_and_added(self):
        old={'x':{'type':'int','required':True},'y':{'type':'str','required':False}}
        new={'x':{'type':'int','required':False,'nullable':True},'z':{'type':'str','required':True}}
        result=check(old,new)
        self.assertFalse(result['backward_reader_compatible'])
        self.assertEqual(len(result['breaking_changes']),2)
        self.assertEqual(result['added_fields'],['z'])

    def test_optional_removal(self):
        self.assertTrue(check({'x':{'type':'str','required':False}}, {})['backward_reader_compatible'])
