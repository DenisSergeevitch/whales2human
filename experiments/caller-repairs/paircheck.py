"""T-4910. Verify the original T-4410 fits using within-cell pair differences."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from statistics import mean

import direct
import sample


def check(rows, labels):
    # Each pair is absent from training if either end belongs to the held day.
    cells = defaultdict(list)
    targets = defaultdict(list)
    for i, (row, name) in enumerate(zip(rows, labels, strict=True)):
        cells[name, row.kind].append(row)
        targets[row.day].append(i)
    parts = {}
    for key, group in cells.items():
        out = defaultdict(lambda: [0]*5)
        for r in group:
            for d in (None, r.day):
                out[d][0] += 1
                out[d][1] += r.x
                out[d][2] += r.y
        for u, v in combinations(group, 2):
            dx, dy = u.x-v.x, u.y-v.y
            for d in {None, u.day, v.day}:
                out[d][3] += dx*dx
                out[d][4] += dx*dy
        parts[key] = out

    gains, slopes = {}, {}
    for omit in [None, *targets]:
        means = {}
        xx = xy = F(0)
        for key, terms in parts.items():
            minus = terms[omit] if omit else (0,)*5
            n, x, y, a, b = (p-q for p, q in zip(terms[None], minus))
            if n >= 2:
                means[key] = F(x, n), F(y, n)
                xx += F(a, n)
                xy += F(b, n)
        slope = slopes[omit] = xy/xx if xx > 10**12 else F(0)
        for i in targets.get(omit, []):
            r = rows[i]
            key = labels[i], r.kind
            if key in means:
                mx, my = means[key]
                gains[i] = (abs(r.y-my)-abs(r.y-my-slope*(r.x-mx)))/10**12
    assert (slopes[None], gains) == direct.replay(rows, labels)
    point, daily, counts = sample.score(rows, labels)
    assert point == slopes[None]
    assert counts == Counter(rows[i].day for i in gains)
    assert daily == {d: mean(gains[i] for i in targets[d] if i in gains) for d in counts}
    return gains, slopes
