"""Synthetic checks in milliseconds. No source tables needed."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_span as m
from paired_span_check import anchors, compare, shape
from paired_span_stream import shifts, summarize


REC = 'sw061b001'
DAY = m.DATES[REC[:6]]


def row(line, role, start, length=400):
    return m.Row(line, role, (F(start), F(start+length)))


def rows(b1=100, a2=2000, b2=2200):
    return [row(1, 1, 0), row(2, 2, b1), row(3, 1, a2, 600), row(4, 2, b2, 500)]


class TestPairedSpan(unittest.TestCase):
    def test_equal_spans_can_end_apart(self):
        r = m.quartet(REC, *rows())
        self.assertEqual((r['first_lag'], r['lag'], r['drift'], r['diff']), (100, 200, 100, -100))
        self.assertEqual(m.offsets([r], 'span'), [0])
        self.assertEqual(m.offsets([r], 'finish'), [100])

    def test_forecast_never_reads_either_final_length(self):
        a, b, x, y = rows()
        before = m.quartet(REC, a, b, x, y)
        after = m.quartet(REC, a, b, row(3, 1, 2000, 50), m.Row(4, 2, (F(2200),)))
        self.assertEqual(before['pred'], after['pred'])
        self.assertNotEqual(before['err'], after['err'])
        self.assertNotIn('first', m.components(after))

    def test_forecast_direction_cap_and_floor(self):
        self.assertEqual(m.forecast(400, 400, 2000, 100),
                         dict(own=400, coda=400, span=375, finish=350, wrong=425))
        self.assertEqual(m.forecast(100, 20, 50, 1000)['span'], 0)

    def test_windows_are_inclusive(self):
        for seq, reason in [(rows(2000, 10000, 12000), 'eligible'),
                            (rows(2000, 10000, 12001), 'pair_gap'),
                            (rows(2000, 10001, 12000), 'period'),
                            (rows(100, 800, 900), 'eligible'),
                            (rows(100, 800, 899), 'too_recent'),
                            (rows(100, 400, 900), 'overlap_self')]:
            with self.subTest(reason=reason):
                _, counts = m.select({REC: seq}, set())
                self.assertEqual(counts[DAY][reason], 1)

    def test_reverse_first_pair_keeps_roles(self):
        seq = rows()
        seq[0] = row(1, 1, 200)
        cases, _ = m.select({REC: seq}, set())
        self.assertEqual(cases[0]['ids'], [1, 2, 3, 4])
        self.assertEqual(cases[0]['first_lag'], -100)

    def test_tie_outside_quartet_and_disputed_credit(self):
        tied = rows() + [row(5, 3, 2200)]
        self.assertFalse(m.select({REC: tied}, set())[0])
        self.assertFalse(m.select({REC: rows()}, {2})[0])

    def test_disjoint_is_greedy_by_time(self):
        cases = [dict(rec=REC, start=i, ids=range(i, i+4)) for i in (7, 5, 2, 1)]
        self.assertEqual([r['start'] for r in m.disjoint(cases)], [1, 5])

    def test_rotate_both_lengths_together_within_ordered_roles(self):
        r = m.quartet(REC, *rows())
        s = m.quartet(REC, row(5, 1, 2800), row(6, 2, 3100),
                      row(7, 1, 4800, 900), row(8, 2, 5000, 1000))
        cases = [s, r, dict(r, rec='sw061b002'), dict(r, roles=(2, 1))]
        self.assertEqual(m.groups_of(cases), [[r, s]])
        self.assertEqual(m.offsets([r, s], 'span'), [0, 400])
        stats = m.summarize(cases, 'span')
        self.assertEqual(stats['n'], 2)
        self.assertEqual(stats['equal'], dict(observed=0, rotated=100, gain=100))
        self.assertEqual(compare(cases, 'span')['equal'], stats['equal'])

    def test_anchor_allows_intervening_role_and_reverse_distant_returns(self):
        seq = rows(a2=6000, b2=2000) + [row(5, 3, 1400)]
        self.assertFalse(m.select({REC: seq}, set())[0])
        cases, _ = anchors({REC: seq}, set())
        self.assertEqual([r['ids'] for r in cases], [[1, 2, 3, 4]])
        self.assertEqual(cases[0]['lag'], -4000)

    def test_anchor_never_substitutes_a_later_clean_return(self):
        seq = rows() + [row(5, 1, 4000)]
        cases, counts = anchors({REC: seq}, {3})
        self.assertFalse(cases)
        self.assertEqual(counts[DAY]['unclear_return'], 1)

    def test_rotate_preserves_attached_pause_and_fixed_final_start(self):
        seq = rows()+[row(5, 1, 5000, 200)]
        actual, shifted = shifts(seq)
        self.assertCountEqual(actual, seq)
        by_id = {r.line: r for r in shifted}
        self.assertEqual([by_id[i].start for i in (3, 1, 5)], [0, 3000, 5000])
        self.assertEqual(by_id[1].start-by_id[3].marks[-1], 2400)
        self.assertEqual(by_id[5].start-by_id[1].marks[-1], 1600)
        for i in (2, 4, 5):
            self.assertEqual(by_id[i], seq[i-1])
        self.assertFalse(list(shifts(rows())))

    def test_record_weights_then_equal_dates(self):
        def dummy(x):
            return dict(period=x, length=x, span=x)
        result = summarize({REC: (3, [dummy(4), dummy(0)]),
                            'sw061b002': (1, [dummy(8), dummy(0)]),
                            'sw078a001': (1, [dummy(9), dummy(9)])})
        span = result['results']['span']
        self.assertEqual(span['equal']['observed'], 7)
        self.assertEqual(span['equal']['gain'], F(-5, 4))
        self.assertEqual(span['pooled']['gain'], -2)

    def test_shape_ignores_scale_and_origin(self):
        self.assertEqual(shape(m.Row(1, 1, tuple(map(F, (0, 10, 30, 40, 50))))),
                         shape(m.Row(2, 2, tuple(map(F, (5, 25, 65, 85, 105))))))


if __name__ == '__main__':
    unittest.main()
