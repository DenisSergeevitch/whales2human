"""Synthetic audit checks. Run python3 -IB experiments/test_interference_audit.py."""
from fractions import Fraction as Q
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interference_audit as a


class Checks(unittest.TestCase):
    def test_strict_category(self):
        for d, key in [('0.0999', 'subgrid'), ('0.1', 'band'), ('10', 'band'), ('10.01', 'far')]:
            self.assertEqual(a.category(Q(d)), key)

    def test_strict_union(self):
        t = a.GRID
        self.assertEqual(a.bounds([2*t], t, True), (0, 0))
        self.assertEqual(a.bounds([0], t, True), (0, 1))
        self.assertEqual(a.bounds([-t, t], t, True), (0, 1))
        self.assertEqual(a.bounds([-t/2, t/2], t, True), (1, 1))

    def test_closed_union(self):
        self.assertEqual(a.bounds([Q('10.1')], 10, False), (0, 1))
        self.assertEqual(a.bounds([Q('9.9')], 10, False), (1, 1))
        self.assertEqual(a.bounds([-10, 10], 10, False), (1, 1))
        self.assertEqual(a.bounds([Q('10.2')], 10, False), (0, 0))

    def test_key_ignores_ipi_and_rec(self):
        r = dict(REC='test', nClicks='2', TsTo='10.1', ICI1='0.5', IPI1='0')
        s = dict(r, REC='alt', TsTo='10.100', ICI1='0.50', IPI1='1.0')
        self.assertEqual(a.key(r, 'tag'), a.key(s, 'tag'))
        self.assertNotEqual(a.key(r, 'tag'), a.key(dict(s, ICI1='.500001'), 'tag'))

    def test_prefilter_impossible_counts(self):
        source = Mock()
        source.open.return_value = StringIO(
            'Tag,nClicks,TsTo,ICI1\nsw106a,54,1,.1\nsw106a,2,2,.1\n')
        row, = a.records(source, True, {('sw106a', 2)})
        self.assertEqual(row[0], 3)

    def test_closest_indices(self):
        u = a.m.Mark(7, 1, Q(0), (Q(100),)*4)
        v = a.m.Mark(8, 2, Q(100), (Q(100),)*4)
        linked = {7: (11, dict(IPI2='0', IPI3='1.0', IPI4='2')),
                  8: (12, dict(IPI2='1', IPI3='', IPI4='4'))}
        r = a.inspect(a.m.Pair('sw106a001', u, v), linked)
        self.assertEqual((r['indices'], r['ties'], r['subgrid_count']), ((3, 2), 2, 2))
        self.assertEqual(r['closest'], ['equal'])
        self.assertEqual(r['others'].count('missing'), 3)
        self.assertEqual(r['others'].count('nonpositive'), 2)
        self.assertEqual(a.summarize([r])['others']['valid'], 3)

    def test_numeric(self):
        self.assertEqual(a.resolution(['0.0101', '0.0102'])['grid_ms'], .1)
        self.assertEqual(a.compare_ipi((a.number('0.00'), a.number('0'))), 'nonpositive')
        self.assertEqual(a.compare_ipi((a.number('nan'), Q(5))), 'missing')
        self.assertEqual(a.compare_ipi(None), 'unlinked')


if __name__ == '__main__':
    unittest.main()
