"""Offline checks with invented minutes, no source data."""
import runpy
import unittest
from pathlib import Path

r = runpy.run_path(str(Path(__file__).with_name("buzz_effort_rank.py")))


class TestRank(unittest.TestCase):
    def test_clock(self):
        # t=300 s: a bin starting at 180 s just qualifies. One ms later does not.
        self.assertEqual(r["cue_start"](300000, 0), 180000)
        self.assertEqual(r["cue_start"](300000, 1), 120001)
        self.assertEqual(r["cue_start"](300000, -1), 179999)

    def test_present_not_future(self):
        row = r["Minute"]
        m = r["M"]
        a = {i*m: row(i, 110, i, i % 2, True) for i in range(10)}
        b = a.copy()
        sample = r["history"](a, b, 5*m, 0)
        self.assertEqual((sample.a, sample.cue, sample.pre, sample.last), (3, 1, 0, 4))
        a[4*m] = b[5*m] = row(5, 110, 100, 0, False)
        self.assertEqual(r["history"](a, b, 5*m, 0), sample)
        del b[m]
        self.assertEqual(r["history"](a, b, 5*m, 0), "B gap")

    def test_nearest_ties(self):
        # Training rows ordered by position. Last of 41 identical histories loses.
        import numpy as np
        x = np.zeros((41, 2))
        self.assertEqual(r["predict"](x, np.arange(41), x[:1]).item(), sum(range(40)))

    def test_matching(self):
        f = r["match"]
        # Positions 0,6 and 0,7 compete; closer forecast beats shorter time.
        p = [0] + [99]*5 + [40, 0] + [200]*8 + [0]
        c = [0]*6 + [1]*11
        self.assertEqual(list(f(p, c)), [(7, 0)])
        self.assertEqual(list(f(p[:7], c[:7])), [(6, 0)])
        self.assertEqual(list(f([0]*6, [1]*5+[0])), [])

    def test_score(self):
        # Actual differences +2 and -1, history differences 0 and +1.
        out = r["score"]([(2, 0, 0, 1, 0), (-1, 1, 0, -1, 1)])
        self.assertEqual(tuple(out[:3]), (4, 5, 2.5))
        self.assertEqual(out[3], 0)

    def test_runs(self):
        t, h = r["Trial"], r["History"]

        def sample(i):
            return t("B", i, h(i, int(i == 7), 2, 4, (), ()), i)

        rows = [sample(i) for i in range(1, 8)]
        self.assertEqual(list(r["contrasts"](rows, [0]*7, [0]*7)), [(6, 0, 0, 0, 0)])
        rows[3] = sample(50)
        self.assertFalse(list(r["contrasts"](rows, [0]*7, [0]*7)))

    def test_holdout(self):
        t, h = r["Trial"], r["History"]
        train = [t("A", i, h(i, 0, 0, 0, (0,), (0,)), 3) for i in range(40)]
        for n in (0, 100):
            held = [t("B", 99, h(87, 1, 0, 0, (0,), (0,)), n)]
            joint, own = r["forecasts"]({1: held, 3: train}, 1)
            self.assertEqual((joint.item(), own.item()), (120, 120))

    def test_equal_group_summary(self):
        t, h = r["Trial"], r["History"]
        from contextlib import redirect_stdout
        from io import StringIO

        # Unequal group sizes. Constant histories give zero predicted contrasts.
        groups = {g: [t(str(g), i, h(i, i % 2, 0, 0, (0,), (0,)), g+d*(i % 2))
                      for i in range(size)]
                  for g, d, size in [(1, 0, 42), (3, 1, 56), (8, 2, 70), (9, -1, 84)]}
        log = StringIO()
        with redirect_stdout(log):
            scores = r["evaluate"](groups, "primary")
        self.assertEqual(tuple(scores[:3]), (1.5, 1.5, 1.5))
        self.assertIn("equal-group rank 62.50%", log.getvalue())
        self.assertIn("RETIRE", log.getvalue())


def audit(path):
    from dataclasses import replace
    from itertools import groupby

    import numpy as np

    data = r["load"](path)
    groups = r["trials"](data, 0)
    m = r["M"]
    total = 0
    print("B eligible marks runs matched_runs lag_s")
    for g, pair in r["PAIRS"].items():
        held = groups[g]
        joint, own = r["forecasts"](groups, g)
        for tag, donor in (pair, pair[::-1]):
            a, b = data[donor], data[tag]
            take = [i for i, x in enumerate(held) if x.tag == tag]
            runs = [list(ix) for _, ix in groupby(take, lambda i, rows=held: rows[i].b-i)]
            matched = sum(bool(list(r["match"]([joint[i] for i in ix],
                                              [held[i].h.cue for i in ix]))) for ix in runs)
            lag = set()
            for i in take:
                t = min(b) + (held[i].b-b[min(b)].pos)*m
                phase = min(a) % m
                s = r["cue_start"](t, phase)
                lag.add((t-s-m)/1000)
                earlier = {s-j*m: a[s-j*m] for j in range(3)}
                past = {t-j*m: b[t-j*m] for j in range(1, 6)}
                past[t] = replace(b[t], buzz=99, n=-777, use=False)
                if r["history"](earlier, past, t, phase) != held[i].h:
                    raise ValueError(f"Future dependency at {held[i].b}")
                total += 1
            print(tag, len(take), sum(held[i].h.cue for i in take), len(runs), matched, lag)
        changed = [replace(x, y=x.y+10000) for x in held]
        p, q = r["forecasts"]({**groups, g: changed}, g)
        if not (np.array_equal(p, joint) and np.array_equal(q, own)):
            raise ValueError(f"Held-out outcome dependency in {g}")
    print(total, "unchanged")


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3 and sys.argv[1] == "--audit":
        audit(Path(sys.argv[2]))
    else:
        unittest.main()
