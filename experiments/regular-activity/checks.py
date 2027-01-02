"""Small deterministic tests independent of the field records."""
from bisect import bisect_right
from itertools import groupby, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import shared
from detector import features, hits, learned, rigid, starts
import numpy as np


def manual(ts, second):
    t = second*1000
    out = []
    for lo, hi in [(-30000, -10000), (-10000, -3000), (-3000, 0), (0, 3000), (3000, 10000)]:
        row = [0]*5
        for i, v in enumerate(ts):
            if t+lo <= v < t+hi:
                gap = v-ts[i-1] if i else float('inf')
                row[bisect_right([200, 500, 1000, 2001], gap)] += 1
        out.extend(row)
    out.extend([min([10000]+[t-v for v in ts if v < t]),
                min([10000]+[v-t for v in ts if v >= t])])
    return out


def smooth(mask):
    s = list(mask)
    for i, value in enumerate(mask):
        if not value and any(0 <= j and j+d < len(s) and mask[j] and mask[j+d]
                             for d in (2, 3) for j in range(i-d+1, i)):
            s[i] = True
    result = []
    n = 0
    for positive, group in groupby(s):
        k = len(list(group))
        if positive and k >= 4:
            result.append((1000*n, 1000*(n+k)))
        n += k
    return result


for seq in [[], [0], [0, 199, 399, 899, 1899, 3899, 5900, 7000, 10000, 30000],
            [0, 1, 200, 500, 1000, 2001, 3000, 13000, 23000]]:
    seconds = np.arange(60)
    x = features(np.array(seq, dtype=np.int64), seconds)
    assert x.tolist() == [manual(seq, int(s)) for s in seconds]
for bits in product([False, True], repeat=11):
    assert learned(np.asarray(bits)) == smooth(bits)
ts = np.array([0, 200, 400, 900, 2900, 4901])
assert rigid(ts) == [(0, 2900)]
assert shared(ts, ts+3000, 2000)
assert not shared(ts, ts+3001, 0)
assert not shared(ts, ts, 2001)
assert shared(ts, ts+[0, 1, 2, 2, 2, 2], 0)
assert not shared(ts, ts+[0, 2, 4, 4, 4, 4], 0)
assert starts([(0, 0), (20000, 20100), (140100, 145000)], 20000, 140100).tolist() == [20000, 140100]
assert hits(np.array([0, 20000, 40000]), np.array([-2000, 22000, 42001])) == 2
print('Feature edges, 2048 masks, gap limits, opening matches and hit endpoints passed.')
