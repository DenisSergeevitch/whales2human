"""Constructed inputs only. Run with Python 3.11 or later."""
import random
import sys
from contextlib import redirect_stdout
from io import StringIO
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score as s


def one(sequence, start=15000, duration=300, additional=(), variant="main"):
    a = s.Bout(2, start, start+2100, -170, 7, .04)
    b = s.Sector(2, 165, sequence)
    return s.cases([("2022", "sample.20220719", duration, [a, *additional], [b])], variant)


class Tests(unittest.TestCase):
    def test_known_answer_and_target_erasure(self):
        # At bin 30 only 12 and 23 qualify. The older one succeeds, the later fails.
        x = ["0"]*60
        for k in (12, 23, 30):
            x[k-3:k] = list("101")
        x[14] = "1"
        x[30] = "1"  # in the skipped bin only
        before = "".join(x)
        after = before[:30] + "1"*30
        for seq, y in [(before, 0), (after, 1)]:
            row, = one(seq)[0]
            self.assertEqual((row.y, row.past), (y, ((12, 1), (23, 0))))
            self.assertEqual(row.delta, y-.5)
            self.assertEqual(row.placebo(), -1)
            encoded = seq.replace("1", "Z")
            other, = check.rebuild(300, {2: (150, 171)}, encoded)
            self.assertEqual(other, (2, (30, "101", y, 2, 1, "12 23")))

    def test_edges_spacing_and_closed_ends(self):
        group = [s.Bout(i, t, t+1, 0, 5, .1) for i, t in enumerate([5900, 6000, 15000, 24001])]
        self.assertEqual(list(s.anchors(group, 301, Counter())), [group[-1]])
        closed = s.Bout(3, 13000, 13500, 10, 6, .05)
        self.assertFalse(s.clear(30, [closed]))
        self.assertTrue(s.clear(22, [closed]))
        self.assertEqual(one("1"*60, variant="far")[0], [])  # ±180 wrap
        self.assertEqual(one("1"*60, additional=(s.Bout(3, 16000, 18900, 0, 6, .1),))[0], [])
        self.assertEqual(one("1"*32)[1]["missing"], 1)
        self.assertEqual(one("0"*60)[1]["inactive"], 1)

    def test_disjoint_and_abstain(self):
        first, = one("1"*60, start=6000)[0]
        self.assertFalse(first.past)
        last, = one("1"*60, start=24000)[0]
        self.assertEqual((last.past[0][0], last.past[-1][0]), (12, 41))
        self.assertEqual(one("1"*60, variant="longer")[0][0].past[-1][0], 20)
        self.assertEqual(one("1"*60, variant="early")[0][0].k, 23)
        self.assertEqual(one("1"*60, variant="future")[0][0].past[0][0], 38)

    def test_uniform_time_and_cluster(self):
        mass = dict(s.random_grid(293))
        self.assertAlmostEqual(sum(mass.values()), 1)
        self.assertAlmostEqual(mass[47], .5/173)
        self.assertEqual(s.interval([(100, .25), (100, .75)]), (.5, .5))

    def test_reweighting(self):
        # A persistent direction can enter at every time, the other at only two.
        a = s.Bout(2, 15000, 16800, 0, 7, .04)
        b1 = s.Sector(2, 80, "1"*60)
        b2 = s.Sector(3, 100, "0"*28+"11"+"0"*30)
        with redirect_stdout(StringIO()):
            random_time, fixed, fixed_h, real = s.recount([("2022", "x", 300, [a], [b1, b2])])
        self.assertAlmostEqual(random_time, 36/38)
        self.assertEqual((fixed, fixed_h, real), (.5, .5, .5))

    def test_cross_check_generated_files(self):
        rng = random.Random(19)
        for _ in range(400):
            seconds = rng.choice([292, 533])
            marks = "".join(rng.choices("012ABC", k=seconds//5))
            starts = sorted(rng.sample(range(0, seconds-25), rng.randrange(1, 8)))
            calls = {i: (t, t+rng.randrange(20, 50)) for i, t in enumerate(starts)}
            a = [s.Bout(i, t*100, u*100, 120, 8, .04) for i, (t, u) in calls.items()]
            b = s.Sector(2, 50, "".join(str(int(int(x, 36) > 1)) for x in marks))
            rows, _ = s.cases([("2022", "file", seconds, a, [b])])
            self.assertEqual([(r.a.row, r.y, [j for j, y in r.past]) for r in rows],
                             [(i, v[2], list(map(int, v[-1].split())))
                              for i, v in check.rebuild(seconds, calls, marks)])

    def test_wrong_version(self):
        with TemporaryDirectory() as d:
            (Path(d) / "2022-bouts.csv").write_text("changed")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                s.verify(Path(d))


if __name__ == "__main__":
    unittest.main()
