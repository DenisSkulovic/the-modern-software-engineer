import copy
import csv
from datetime import date
from pathlib import Path
import tempfile
import unittest

import cards


class CardIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / cards.ASSETS).mkdir()
        self.topics = {'TXN-08': {'id': 'TXN-08', 'domain': 'TXN', 'depth': '1', 'topic': 'Idempotency', 'priority': 'core'},
                       'TXN-09': {'id': 'TXN-09', 'domain': 'TXN', 'depth': '3', 'topic': 'Outbox', 'priority': 'core'}}
        self.domains = {'TXN': 'Transactions'}
        self.assets = [dict(zip(cards.FIELDS, [f'study pics/TXN-08-p{n:02d}.png', 'card', 'TXN-08', 'TXN', str(n), '2', 'no', ''])) for n in (1, 2)]
        for a in self.assets:
            (self.root / a['path']).touch()
        self.events = [{'at': date.today().isoformat(), 'topic_id': 'TXN-08'}]

    def check(self):
        cards.validate(self.root, self.topics, self.domains, self.assets, self.events)

    def test_complete_parts_and_encoded_links(self):
        self.check()
        output = cards.render_index(self.topics, self.domains, self.assets)
        self.assertIn('study%20pics/TXN-08-p01.png', output)
        self.assertIn('| L1 | 1 | 1 |', output)
        self.assertIn('| L3 | 0 | 1 |', output)

    def test_incomplete_parts(self):
        (self.root / self.assets.pop()['path']).unlink()
        with self.assertRaisesRegex(ValueError, 'parts'):
            self.check()

    def test_duplicate_parts(self):
        self.assets[1].update(part='1', legacy_name='yes', note='old name')
        with self.assertRaisesRegex(ValueError, 'parts'):
            self.check()

    def test_unknown_topic(self):
        self.assets[0]['topic_id'] = 'BAD-01'
        with self.assertRaisesRegex(ValueError, 'topic'):
            self.check()

    def test_orphan(self):
        (self.root / cards.ASSETS / 'orphan.png').touch()
        with self.assertRaisesRegex(ValueError, 'Unindexed'):
            self.check()

    def test_missing_image(self):
        (self.root / self.assets[0]['path']).unlink()
        with self.assertRaisesRegex(ValueError, 'missing'):
            self.check()

    def test_overview_not_counted(self):
        a = dict(zip(cards.FIELDS, ['study pics/TXN-OVERVIEW.png', 'overview', '', 'TXN', '', '', 'no', 'Overview']))
        (self.root / a['path']).touch()
        self.assets.append(a)
        self.check()
        self.assertIn('| L1 | 1 | 1 |', cards.render_index(self.topics, self.domains, self.assets))

    def test_duplicate_discovery(self):
        self.events.append(dict(self.events[0]))
        with self.assertRaisesRegex(ValueError, 'discovery'):
            self.check()

    def test_discovery_separate_from_card_inventory(self):
        self.events.clear()
        self.check()
        self.assertIn('| L1 | 0 | 0 | 1 |', cards.render_discovery(self.topics, self.domains, self.assets, self.events))
        self.assertIn('| L1 | 1 | 1 |', cards.render_index(self.topics, self.domains, self.assets))


if __name__ == '__main__':
    unittest.main()
