import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from recall import catalogue, choose, fold, read_events

DAY = date(2026, 12, 1)


def event(topic, score, at=DAY, **extra):
    return {'topic': topic, 'score': score, 'at': at.isoformat(), **extra}


class RecallTests(unittest.TestCase):
    def setUp(self):
        self.topics, self.domains = catalogue()

    def test_catalogue_and_breadth(self):
        selected = choose(self.topics, {}, DAY, 3)
        self.assertEqual(len({r['domain'] for r in selected}), 3)
        self.assertTrue(all(r['priority'] == 'core' for r in selected))

    def test_intervals_and_reset(self):
        k = 'ARC-01'
        self.assertEqual(fold([event(k, 0)])[k]['due'], DAY + timedelta(days=1))
        second = DAY + timedelta(days=21)
        s = fold([event(k, 3), event(k, 3, second)])[k]
        self.assertEqual(s['due'], second + timedelta(days=45))
        s = fold([event(k, 3), event(k, 1, second)])[k]
        self.assertEqual(s['streak'], 0)
        self.assertEqual(s['due'], second + timedelta(days=3))

    def test_same_day_and_confidence(self):
        k = 'ARC-01'
        s = fold([event(k, 3), event(k, 3)])[k]
        self.assertEqual(s['streak'], 1)
        s = fold([event(k, 3, confidence=2)])[k]
        self.assertEqual(s['due'], DAY + timedelta(days=7))

    def test_due_priority_and_no_early_recall(self):
        state = fold([event('ARC-01', 0), event('ARC-02', 3)])
        rows = choose(self.topics, state, DAY + timedelta(days=1), 3)
        self.assertEqual(rows[0]['id'], 'ARC-01')
        self.assertNotIn('ARC-02', [r['id'] for r in rows])

    def test_two_due_and_new(self):
        state = fold([event(k, 0) for k in ('ARC-01', 'ARC-02', 'ARC-03')])
        rows = choose(self.topics, state, DAY + timedelta(days=1), 3)
        self.assertEqual([r['id'] for r in rows[:2]], ['ARC-01', 'ARC-02'])
        self.assertNotIn(rows[2]['id'], state)

    def test_invalid_log_refused(self):
        with TemporaryDirectory() as d:
            p = Path(d) / 'ledger.jsonl'
            p.write_text('{"topic":"FAKE-01","score":3,"at":"2026-12-01"}\n')
            with self.assertRaises(ValueError):
                read_events(p, self.topics, DAY)


if __name__ == '__main__':
    unittest.main()
