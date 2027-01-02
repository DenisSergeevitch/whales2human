"""The older forecast of T-2097 from whales "too far away to be the same one" (../moves-together/review.py), with room for the length of a recording and for wrong
distances. After the scores of again.py, no vote.

    python3 hour_tables.py          # hour-tables.txt

There a whale could swim 2 m/s from the start of one recording to the start of the other, and distances were taken as exact. Here 2.5 m/s, nine minutes more
(the longest recording), and the spare way of again.py by distance."""
import sys
from pathlib import Path

import numpy as np

X = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(X / "moves-together"))
import review as R  # noqa: E402
from again import FAST, SURE  # noqa: E402

np.seterr(all="ignore")
first = R.pairs


def pairs(D, other, room=True, kind=None):
    ok, gap = first(D, other)
    if other and room:
        a = np.radians(D["bear"])
        at = np.stack([D["far"] * np.cos(a), D["far"] * np.sin(a)], 1)
        band = SURE["development" if D is dev else "test"][np.digitize(D["far"], [2000, 2500, 3000, 3500])]
        ok &= np.hypot(*(at[:, None] - at).transpose(2, 0, 1)) > FAST * (abs(gap) * 3600 + 540) + np.maximum(band[:, None], band)
    return ok, gap


dev, test = R.read(X / "lander-moved/tables/development-whales.csv"), R.read(X / "moves-together/range-fix/test-whales.csv")
for say, room in (("as published", False), ("with room for the recording and for wrong distances", True)):
    R.pairs = lambda D, other, r=room: pairs(D, other, r)
    print(say)
    for name, D in (("development", dev), ("test", test)):
        ok, gap = R.pairs(D, True)
        m = ok & (gap >= .2) & (gap <= 1.5)
        print(f"  {name}: {m.sum()} pairs, {m.any(1).sum()} later whales on {len(set(D['day'][m.any(1)]))} days")
    if min((lambda m: m.any(1).sum())(R.pairs(D, True)[0] & (R.pairs(D, True)[1] >= .2) & (R.pairs(D, True)[1] <= 1.5)) for D in (dev, test)) >= 30:
        R.forecast(dev, test, True)
