import unittest

from dag_impact import analyze


def task(name, parents=(), minutes=1):
    return {'id': name, 'depends_on': list(parents), 'duration_minutes': minutes}


class DagImpactTests(unittest.TestCase):
    def setUp(self):
        self.tasks = [task('raw', minutes=3), task('clean', ['raw'], 5),
                      task('audit', ['raw'], 2), task('dashboard', ['clean', 'audit'], 4),
                      task('independent', minutes=7)]

    def test_diamond_impact(self):
        result = analyze(self.tasks, ['raw'])
        self.assertEqual(result['downstream_affected'], ['audit', 'clean', 'dashboard'])
        self.assertEqual(result['rebuild_critical_path'], ['raw', 'clean', 'dashboard'])
        self.assertEqual(result['rebuild_lower_bound_minutes'], 12)
        self.assertEqual(result['rebuild_serial_minutes'], 14)

    def test_partial_rebuild_uses_unchanged_inputs(self):
        result = analyze(self.tasks, ['clean'])
        self.assertEqual(result['rebuild_order'], ['clean', 'dashboard'])
        self.assertEqual(result['rebuild_lower_bound_minutes'], 9)
        self.assertEqual(result['full_lower_bound_minutes'], 12)

    def test_changed_overlap_deduplicates(self):
        self.assertEqual(analyze(self.tasks, ['raw', 'clean', 'clean'])['rebuild_order'],
                         ['raw', 'audit', 'clean', 'dashboard'])

    def test_input_order_independent(self):
        self.assertEqual(analyze(self.tasks, ['raw']), analyze(list(reversed(self.tasks)), ['raw']))

    def test_leaf_only(self):
        self.assertEqual(analyze(self.tasks, ['dashboard'])['rebuild_lower_bound_minutes'], 4)

    def test_empty_change(self):
        self.assertEqual(analyze(self.tasks, [])['rebuild_order'], [])
        self.assertEqual(analyze([], [])['full_lower_bound_minutes'], 0)

    def test_cycle_rejected(self):
        with self.assertRaisesRegex(ValueError, 'cycle detected'):
            analyze([task('a', ['b']), task('b', ['a'])], [])

    def test_unknown_parent_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown dependency'):
            analyze([task('a', ['missing'])], [])

    def test_unknown_change_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown or invalid'):
            analyze(self.tasks, ['oops'])

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate task'):
            analyze([task('a'), task('a')], [])
        with self.assertRaisesRegex(ValueError, 'duplicate dependencies'):
            analyze([task('a'), task('b', ['a', 'a'])], [])

    def test_bad_duration_rejected(self):
        for value in (-1, float('inf'), float('nan'), True):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'invalid duration'):
                analyze([task('a', minutes=value)], [])

    def test_zero_duration_and_ties(self):
        result = analyze([task('b', minutes=0), task('a', minutes=0), task('c', ['b', 'a'], 2)], ['a', 'b'])
        self.assertEqual(result['full_critical_path'], ['a', 'c'])
        self.assertEqual(result['rebuild_lower_bound_minutes'], 2)
