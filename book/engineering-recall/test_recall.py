import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from recall import catalogue, choose, fold, read_events, layer_ready, unlocked, strong, packet
import csv
import shutil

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
        state = fold([event(k, 0) for k in ('ARC-01', 'ARC-03', 'ARC-05')])
        rows = choose(self.topics, state, DAY + timedelta(days=1), 3)
        self.assertEqual([r['id'] for r in rows[:2]], ['ARC-01', 'ARC-03'])
        self.assertNotIn(rows[2]['id'], state)

    def through(self, depth, extensions=False):
        return fold([event(k, 3) for k, r in self.topics.items()
                     if r['depth'] <= depth and (extensions or r['priority'] == 'core')])

    def test_all_initial_selections_are_foundations(self):
        rows = choose(self.topics, {}, DAY, 20)
        self.assertEqual(len(rows), 20)
        self.assertEqual(len({r['domain'] for r in rows[:17]}), 17)
        self.assertTrue(all(r['depth'] == 1 and r['priority'] == 'core' for r in rows))
        self.assertEqual(rows[0]['id'], 'TXN-01')

    def test_batch_does_not_speculatively_unlock(self):
        state = self.through(1)
        del state['TXN-01']
        self.assertEqual([r['id'] for r in choose(self.topics, state, DAY, 20)], ['TXN-01'])
        state.update(fold([event('TXN-01', 3)]))
        self.assertTrue(all(r['depth'] == 2 for r in choose(self.topics, state, DAY, 20)))
        self.assertTrue(choose(self.topics, state, DAY, 20))

    def test_weak_foundation_blocks_even_with_manual_deep_attempt(self):
        state = self.through(1)
        state.update(fold([event('TXN-01', 0), event('TXN-12', 0)]))
        self.assertEqual(choose(self.topics, state, DAY, 3), [])  # weak topic cooling down
        rows = choose(self.topics, state, DAY + timedelta(days=1), 3)
        self.assertEqual([r['id'] for r in rows], ['TXN-01'])
        self.assertFalse(unlocked(self.topics['TXN-12'], self.topics, state))
        self.assertEqual(choose(self.topics, state, DAY, 3, domain='FE'), [])

    def test_due_shallow_review_beats_deeper_fresh_and_due(self):
        state = self.through(1)
        state.update(fold([event('TXN-01', 3, DAY - timedelta(days=21)),
                           event('TXN-02', 0, DAY - timedelta(days=1))]))
        self.assertEqual([r['id'] for r in choose(self.topics, state, DAY, 20)], ['TXN-01'])

    def test_gate_thresholds_and_confidence(self):
        rows = [r for r in self.topics.values() if r['depth'] == 1 and r['priority'] == 'core'][:5]
        state = fold([event(r['id'], 3) for r in rows])
        state.update(fold([event(rows[0]['id'], 2)]))
        self.assertTrue(layer_ready(rows, state))
        state.update(fold([event(rows[1]['id'], 3, confidence=2)]))
        self.assertFalse(layer_ready(rows, state))
        self.assertFalse(strong(state[rows[1]['id']]))
        self.assertEqual(state[rows[1]['id']]['due'], DAY + timedelta(days=7))
        state.update(fold([event(rows[1]['id'], 3, confidence=5), event(rows[0]['id'], 1, confidence=5)]))
        self.assertFalse(layer_ready(rows, state))

    def test_local_domain_and_prerequisite_gates(self):
        state = self.through(1)
        state.update(fold([event('TXN-01', 2)]))
        self.assertTrue(layer_ready([r for r in self.topics.values() if r['depth'] == 1 and r['priority'] == 'core'], state))
        self.assertFalse(unlocked(self.topics['TXN-02'], self.topics, state))
        self.assertTrue(unlocked(self.topics['FE-04'], self.topics, state))
        self.assertEqual(choose(self.topics, state, DAY, 20, domain='TXN'), [])
        # Cross-domain prerequisite can block a topic even where local breadth is strong.
        state = self.through(1)
        state.update(fold([event('RUN-05', 2)]))
        self.assertFalse(unlocked(self.topics['TXN-03'], self.topics, state))
        self.assertTrue(unlocked(self.topics['TXN-02'], self.topics, state))

    def test_progresses_to_l3_and_opt_in_l4(self):
        state = self.through(2)
        rows = choose(self.topics, state, DAY, 20)
        self.assertTrue(rows and all(r['depth'] == 3 and r['priority'] == 'core' for r in rows))
        state = self.through(3, extensions=True)
        self.assertEqual(choose(self.topics, state, DAY, 20), [])
        rows = choose(self.topics, state, DAY, 20, include_extension=True)
        self.assertEqual(len(rows), 17)
        self.assertTrue(all(r['depth'] == 4 and r['priority'] == 'extension' for r in rows))
        state.update(fold([event('TXN-02', 2)]))
        self.assertFalse(unlocked(self.topics['TXN-16'], self.topics, state))

    def test_extension_is_opt_in_and_does_not_block_core(self):
        state = self.through(1)
        self.assertTrue(all(r['depth'] == 2 for r in choose(self.topics, state, DAY, 20)))
        rows = choose(self.topics, state, DAY, 20, include_extension=True)
        self.assertTrue(rows and all(r['depth'] == 2 for r in rows))
        self.assertFalse(any(r['depth'] == 4 for r in rows))
        # L2 extensions remain unseen but cannot stop core L3 progress.
        state = self.through(2)
        self.assertTrue(all(r['depth'] == 3 for r in choose(self.topics, state, DAY, 20)))
        rows = choose(self.topics, state, DAY, 20, include_extension=True)
        self.assertTrue(rows and all(r['depth'] == 2 and r['priority'] == 'extension' for r in rows))

    def test_metadata_in_packet_and_old_event_compatibility(self):
        state = fold([event('TXN-01', 3)])
        result = packet(self.topics['TXN-01'], self.domains, state)
        self.assertEqual(result['depth'], 1)
        self.assertEqual(result['prerequisites'], [])
        self.assertEqual(result['interview_relevance'], 'high')
        self.assertIsNone(result['previous_confidence'])
        self.assertTrue(strong(state['TXN-01']))

    def test_invalid_catalogue_metadata_refused(self):
        from recall import ROOT
        for change in ({'depth': '5'}, {'interview_relevance': 'urgent'},
                       {'prerequisites': 'FAKE-01'}, {'prerequisites': 'TXN-02'},
                       {'prerequisites': 'TXN-01;TXN-01'}, {'prerequisites': ''},
                       {'prerequisites': 'FE-17'}):  # invalid deeper extension
            with self.subTest(change=change), TemporaryDirectory() as d:
                root = Path(d)
                shutil.copy(ROOT / 'domains.csv', root / 'domains.csv')
                with (ROOT / 'topics.csv').open() as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
                    fields = reader.fieldnames
                next(r for r in rows if r['id'] == 'TXN-02').update(change)
                with (root / 'topics.csv').open('w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=fields)
                    writer.writeheader(); writer.writerows(rows)
                with self.assertRaises(ValueError):
                    catalogue(root)

    def test_core_cannot_depend_on_optional_lower_topic(self):
        from recall import ROOT
        with TemporaryDirectory() as d:
            root = Path(d)
            shutil.copy(ROOT / 'domains.csv', root / 'domains.csv')
            with (ROOT / 'topics.csv').open() as f:
                reader = csv.DictReader(f); rows = list(reader); fields = reader.fieldnames
            next(r for r in rows if r['id'] == 'TXN-06')['prerequisites'] = 'API-13'
            with (root / 'topics.csv').open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, 'Invalid prerequisite'):
                catalogue(root)

    def test_invalid_log_refused(self):
        with TemporaryDirectory() as d:
            p = Path(d) / 'ledger.jsonl'
            p.write_text('{"topic":"FAKE-01","score":3,"at":"2026-12-01"}\n')
            with self.assertRaises(ValueError):
                read_events(p, self.topics, DAY)


if __name__ == '__main__':
    unittest.main()
