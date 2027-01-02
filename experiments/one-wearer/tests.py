"""Small hand-checkable cases without downloading any records."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import History, ref, shared, separate
from detector import learned, rigid
from check import blocks, evidence
from timing import allocation
import numpy as np


def history(values, dx=0):
    return History([ref.DepthRow(i*60000+dx, i*60000+dx, z, i, True)
                    for i, z in enumerate(values)])


x = history([100, 100, 100, 100])
assert separate(x, history([120, 80, 119]), 300000)
assert not separate(x, history([120, 81, 119]), 300000)
assert separate(x, history([120, np.nan, 120]), 300000) is None
assert separate(x, history([120, 120, 120], 1), 300000) is None
assert history([100, 180], -30000).at(0, 30000) == 140
assert history([100, 180], -30000).at(0, 29999) is None
assert learned(np.array([1, 0, 0, 1, 0, 0, 0, 1, 1, 1], bool)) == [(0, 4000)]
clicks = np.array([0, 200, 400, 900, 2900, 4901])
assert rigid(clicks) == [(0, 2900)]
for dx in (-3001, -3000, 0, 3000, 3001):
    y = clicks+dx
    assert shared(clicks, y, 2000) == (abs(dx) <= 3000)
    n, lag = evidence({'a': blocks(clicks), 'b': blocks(y)}, 'a', 'b', 2000)
    assert n == 1 and lag.tolist() == [dx]
assert not shared(clicks, clicks, 2001)
assert not shared(clicks, clicks+[0, 2, 4, 4, 4, 4], 0)
ev = [dict(key=('g', 'b', i), row={'h': [1, 1]}, direction=d, distinct=i < 2,
           G=i == 0, P=i == 0) for i, d in enumerate([1, -1, 1])]
w, gain = [1/3]*3, [.75, -.75, .75]
assert allocation(ev, w, gain, 'G', False) == (3, 3, 1/12, 2)
assert allocation(ev, w, gain, 'P', False) == (2, 2, 0, 1)
assert allocation(ev, w, gain, 'P', True) == (1, 0, .25, 1)
print('Pressure, availability, detector, shared openings and assignment checks passed.')
