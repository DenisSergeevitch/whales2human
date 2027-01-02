"""Synthetic controls for the frozen lag comparison."""
import sys
import unittest
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import Coda, TAGS, evaluate, fit, links, parse, score


def coda(row, time, gaps=(100, 300, 200)):
    return Coda(row, "example", F(time), tuple(F(g, 1000) for g in gaps))


class TransferTest(unittest.TestCase):
    def test_match_at_boundary_ignores_time(self):
        a = coda(2, 1)
        b = coda(3, 9000, (102, 298, 200))
        self.assertEqual(links([a], [b]), ([(a, b)], 0))
        self.assertEqual(links([a], [b], reverse=True), ([], 0))
        self.assertEqual(links([a], [coda(4, 1, (103, 300, 200))]), ([], 0))

    def test_no_match_after_removing_an_ambiguous_edge(self):
        a = [coda(2, 3), coda(3, 4, (104, 300, 200))]
        b = [coda(4, 1), coda(5, 2, (102, 300, 200))]
        self.assertEqual(links(a, b), ([], 3))

    def test_gap_screen_and_unused_padding(self):
        r = dict(nClicks="4", TsTo="1", ICI1=".015", ICI2=".4", ICI3=".2", ICI4="0", REC="a")
        self.assertEqual(len(parse(r, 1).gaps), 3)
        for value in ("", ".0149", "nan", "-1"):
            self.assertIsNone(parse(dict(r, ICI3=value), 1))

    def test_known_trend_and_late_outlier(self):
        early = [(coda(2, 10), coda(3, 0)), (coda(4, 111), coda(5, 100))]
        line = fit(early)
        self.assertEqual(line, (10, F(".01")))
        late = [(coda(6, "212.1"), coda(7, 200)), (coda(8, 314), coda(9, 300))]
        self.assertEqual(score(late, line), (F(".55"), 1, 1, (8, 9)))

    def test_worst_tie_uses_row_numbers(self):
        pairs = [(coda(12, 5), coda(8, 3)), (coda(4, 7), coda(9, 5))]
        self.assertEqual(score(pairs, (F(2), 0)), (0, 0, 2, (4, 9)))

    def test_one_late_miss_overrides_good_medians(self):
        groups = {}
        for i in range(1, 6):
            a, b = [], []
            groups[i, TAGS[0]], groups[i, TAGS[1]] = a, b
            for j in range(3):
                t = 100*i+j
                gaps = (100+10*j, 300, 200)
                a.append(coda(2*t, 10+F(101, 100)*t, gaps))
                b.append(coda(2*t+1, t, gaps))
        with redirect_stdout(StringIO()):
            self.assertEqual(evaluate(groups), "pass")
            late = groups[5, TAGS[0]]
            late[-1] = late[-1]._replace(time=late[-1].time + F(".1001"))
            self.assertEqual(evaluate(groups), "retire")


if __name__ == "__main__":
    unittest.main()
