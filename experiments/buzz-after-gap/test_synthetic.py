"""Guard time, target weights and score bounds, without any study data."""
import io
from contextlib import redirect_stdout
from pathlib import Path
import runpy
import unittest

import numpy as np
import pandas as pd
from scipy.special import expit

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
challenge = runpy.run_path(str(Path(__file__).with_name("challenge.py")))
parent = score["parent"]


def tag(shift):
    n = 18
    return parent["source"]["Tag"](
        np.arange(n)*600 + shift, np.arange(1, n+1), np.ones(n, bool),
        np.full(n, 50.), np.ones(n), np.zeros(n), np.zeros(n))


class Guards(unittest.TestCase):
    def test_boundary(self):
        a, b = tag(0), tag(300)
        a.mark[10], b.mark[11], b.active[10] = 1., 1., .25
        tags = {"a": a, "b": b}
        key = ("b", 12, "a")
        with redirect_stdout(io.StringIO()):
            data, rows = score["order"]["histories"](tags, ("a", "b"), 0)
            score["future_check"](tags, rows[rows.clear == 1], data)
            late = parent["trials"](tags, ("a", "b"), 301)
            a.mark[7] = np.nan
            missing = parent["trials"](tags, ("a", "b"), 300)
        self.assertEqual(data[key][1:], (1, 1, 11))  # 30 s allowed
        self.assertEqual(late[key][1:], (0, 1, 10))  # 29.9 s not allowed
        self.assertNotIn(key, missing)
        self.assertEqual(rows[(rows.b == "b") & (rows.br == 12)].clear.item(), 1)
        self.assertGreater(b.active[9:11].sum(), 0)

    def test_one_vote_and_bound(self):
        d = pd.DataFrame(dict(group="199", a=["a", "c", "a"], b="b", br=[3, 3, 4],
                              y=[1, 1, 0], step=[1, 1, 1], m=.5, r=.6, reverse=.4,
                              h=.5, c=.5))
        d["gain"] = np.log([1.2, 1.2, .8])
        self.assertAlmostEqual(score["group_scores"](d).gain.item(), np.log(.96)/2)
        self.assertEqual(score["ceiling"](d)[2], 0.)
        d["m"] = .25
        slope, weight, upper = score["ceiling"](d)
        self.assertGreater(slope, 0)
        self.assertAlmostEqual(weight, np.log(3)/score["SCALE"])
        self.assertAlmostEqual(upper, np.log(4/3)/2)

    def test_both_directions_at_a_clock_tie(self):
        # Only at the exact tie can *both* directions pick the newer bin.
        # With k=1, H=q=.5 the count comparison is constant and the free
        # optimum predicts the observed fraction 2/3 in each direction.
        beta = np.log(1.5)
        m = .2*expit(beta/2) + .8*expit(-beta/2)
        rows = []
        for a, b in [("a", "b"), ("b", "a")]:
            for br, y in enumerate((1, 1, 0)):
                for offset in (-15, 0, 15):
                    newer = int(offset <= 0)
                    inc = newer*beta/4
                    rows.append(dict(a=a, b=b, br=br, ar=br+newer, y=y, weight=1/6,
                                     k=1, h=.5, q_base=0., step=newer, offset=offset,
                                     lag=90-60*newer-offset,
                                     gain=y*inc-np.log1p(m*np.expm1(inc))))
        fixed, free = challenge["envelope"](pd.DataFrame(rows), np.zeros(17))
        self.assertEqual(fixed[1:], (0., 0.))
        self.assertEqual(free[1:3], (0., 0.))
        self.assertAlmostEqual(free[0], (2*np.log(2/(3*m))+np.log(1/(3-3*m)))/3)


if __name__ == "__main__":
    unittest.main()
