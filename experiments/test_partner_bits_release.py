"""Synthetic release-boundary checks for #281. No input files required."""
from decimal import Decimal as D
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_bits_release as check


def mark(row, tag, role, start, gaps=('0.1', '0.1')):
    return check.pb.Mark(row, tag + '001', role, D(start), tuple(map(D, gaps)))


class ReleaseTest(unittest.TestCase):
    def test_last_click_must_precede_cutoff(self):
        for tag, flag in check.FLAGS.items():
            for margin in (0, 30):
                with self.subTest(tag=tag, margin=margin):
                    edge = D(flag - margin)
                    rows = [mark(10, tag, 1, edge - D('0.2000001')),
                            mark(20, tag, 2, edge - D('0.2')),
                            mark(30, tag, 1, edge - D('0.1999999')),
                            mark(40, tag, 1, edge)]
                    days, totals = check.screen(rows, margin)
                    self.assertEqual(days[tag[:5]], rows[:1])
                    self.assertEqual(totals[tag]['straddling'], 2)
                    self.assertEqual(totals[tag]['excluded_role_1'], 2)
                    self.assertEqual(check.screen(rows, None)[0][tag[:5]], rows)

    def test_release_applies_to_one_deployment_only(self):
        keep = mark(2, 'sw090a', 1, '33000')
        remove = mark(3, 'sw090b', 1, '33000')
        retained, _ = check.screen([keep, remove], 30)
        self.assertEqual(retained['sw090'], [keep])

    def test_screen_precedes_duplicate_credit_and_preserves_line_numbers(self):
        rows = [mark(9, 'sw106a', 2, '10'), mark(17, 'sw106a', 1, '11'),
                mark(23, 'sw106b', 1, '32175')]
        before, _ = check.screen(rows, None)
        after, _ = check.screen(rows, 0)
        self.assertFalse(check.pb.select(before['sw106'], 'sw106a')[0])
        eligible, _ = check.pb.select(after['sw106'], 'sw106a')
        self.assertEqual([(t.a.row, t.b.row) for t in eligible], [(9, 17)])

    def test_rebuild_rotation_after_screen(self):
        rows = [mark(2, 'sw106a', 2, '100'), mark(3, 'sw106a', 1, '101'),
                mark(4, 'sw106a', 2, '30654'), mark(5, 'sw106a', 1, '30654.8')]
        for margin, expected in [(None, (2, 2)), (0, (1, 0)), (30, (1, 0))]:
            days, _ = check.screen(rows, margin)
            turns, _ = check.pb.select(days['sw106'], 'sw106a')
            self.assertEqual((len(turns), len(check.pb.rotate(turns))), expected)


if __name__ == '__main__':
    unittest.main()
