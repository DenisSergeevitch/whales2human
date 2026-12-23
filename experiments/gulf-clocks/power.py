"""Chosen after the score: what the planned test finds when whales join less tightly than off Dominica. power.py DIR

As --plan, with every clock wrong by up to 120 s. Joining rates are drawn at random and runs kept with 50 to 60 departures within 120 s, as in the real records.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gulf_clocks as m  # noqa: E402

ev, rng = m.read(sys.argv[1]), np.random.default_rng(m.SEED + 3)
b = m.null(ev, rng, 999)
limit = np.quantile(b[:, 0] - b[:, 1], .95)


def planted(width, kinds, share):
    new = [[k + s for k in e] for e, s in zip(ev, m.slide(rng))]
    for kind in kinds:
        for i, j in m.PAIRS:
            x, y = new[i][kind], new[j][kind]
            for k in np.flatnonzero((y >= m.START) & (y < m.STOP)):
                near = x[abs(x - y[k]).argmin()]
                if abs(near - y[k]) < 900 and rng.random() < share:
                    y[k] = near + rng.uniform(-width, width)
    return [[k + c for k in e] for e, c in zip(new, rng.uniform(-120, 120, 4))]


for what, kinds in (("departures and arrivals", (0, 1)), ("departures only", (0,))):
    for width in (10, 30, 60, 90, 120):
        hit = []
        for _ in range(1200):
            new = planted(width, kinds, rng.uniform(.05, .4))
            if 50 <= m.close(new) <= 60:
                s = m.score(new)
                hit.append(s[0] - s[1] > limit)
        print(f"{what} joined within {width:3d} s: clock error found in {np.mean(hit):.0%} of {len(hit)}")
