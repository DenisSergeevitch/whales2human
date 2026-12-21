"""Synthetic release-screen checks for PR #284."""
from decimal import Decimal
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count_order_release as release


def select(rows, margin):
    source = Mock()
    source.open.return_value = StringIO('REC,Whale,TsTo,nClicks,ICI1\n' + '\n'.join(rows))
    return release.select(source, margin)


class ReleaseChecks(unittest.TestCase):
    def test_strict_end_and_unlisted_tags(self):
        for margin in (0, 30):
            edge = Decimal(release.FLAGS['sw106a']) - margin
            self.assertFalse(release.retained('sw106a', edge, margin))
            self.assertTrue(release.retained('sw106a', edge-Decimal('.0000001'), margin))
            self.assertTrue(release.retained('sw090a', Decimal(40000), margin))

    def test_screen_before_assigning_credit(self):
        # The competing mark on another tag ends exactly at that tag's flag.
        rows = ['sw106a001,1,1,2,.1', 'sw106b001,1,32174.8,2,.2',
                'sw106a001,1,2,2,.2', 'sw106a001,1,3,2,.3']
        self.assertFalse(select(rows, None)[0])
        blocks, audit = select(rows, 0)
        self.assertEqual([m.row for m in blocks[0].marks], [2, 4, 5])
        self.assertEqual(audit['removed']['other_focal'], 1)

    def test_rebuild_short_fragment(self):
        rows = ['sw106a001,1,30652,2,.1', 'sw106a001,1,30653,2,.2',
                'sw106a001,1,30654.7,2,.3']
        before, _ = select(rows, None)
        after, audit = select(rows, 0)
        self.assertEqual(audit['totals']['short_marks'], 2)
        self.assertEqual(release.changes(before, after)['triples']['lost'], 1)


if __name__ == '__main__':
    unittest.main()
