"""Post hoc point limits and the separate stronger geometry check."""
from collections import defaultdict
from itertools import product
from math import fsum, radians, sin
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import HEAVY, depth, inputs, linked, margin, original, score, separation


def endpoints(groups, high):
    """Optimize a ratio over subsets. Each group is one later track."""
    sign = 1 if high else -1
    assert any(v > 0 for fixed, _ in groups for c, v in fixed)

    def trial(q):
        def gain(p):
            return sign*(p[0]-q*p[1])
        out = []
        for fixed, possible in groups:
            extra = sorted(possible, key=gain, reverse=True)
            cumulative = fsum(map(gain, fixed))
            best = cumulative/len(fixed) if fixed else 0.
            k = 0
            for t, pair in enumerate(extra, 1):
                cumulative += gain(pair)
                value = cumulative/(len(fixed)+t)
                if value > best:
                    k, best = t, value
            chosen = fixed + extra[:k]
            if chosen:
                c, v = (fsum(vals)/len(chosen) for vals in zip(*chosen))
                out.append((c, v, len(chosen)))
        a, b, n = map(fsum, zip(*out))
        return a/b, int(n), len(out)

    lo, hi = -1., 1.
    for _ in range(44):
        q = (lo+hi)/2
        if trial(q)[0] > q:
            lo = q
        else:
            hi = q
    got = trial((lo+hi)/2)
    assert lo - 1e-10 < got[0] < hi + 1e-10
    return got


def tiny():
    # Directly enumerate every optional edge, also allowing empty targets.
    rng = np.random.default_rng(3784)
    for n in range(100):
        groups = []
        all_choices = []
        for j in range(3):
            fixed = [(0., 1.)] if j == 0 else []
            possible = []
            for i in range(3):
                x, y = map(int, rng.integers(-2, 3, size=2))
                (fixed if rng.integers(3) == 0 else possible).append((x*y, (x*x+y*y)/2))
            groups.append((fixed, possible))
            choices = []
            for mask in product((0, 1), repeat=len(possible)):
                s = fixed+[z for z, keep in zip(possible, mask) if keep]
                choices.append(tuple(fsum(t)/len(s) for t in zip(*s)) if s else (0, 0))
            all_choices.append(choices)
        scores = []
        for opts in product(*all_choices):
            a, b = map(fsum, zip(*opts))
            scores.append(a/b)
        for high in (False, True):
            expected = (max if high else min)(scores)
            assert abs(endpoints(groups, high)[0]-expected) < 1e-10
    print("100 tiny cases matched unrestricted enumeration")


def stronger(a, b):
    u = 2.5/(1-2.5/1500)

    def allowance(z):
        length = u*(z.last-z.first+1)
        bound = length if z.r-.5 > length else 2*length
        return bound + .5 + 2*z.r*sin(radians(.025))
    return separation(a, b) > u*(b.first-a.last+1) + allowance(a) + allowance(b) + 300


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    tiny()
    rows = inputs()[0][1]
    edges = list(original(rows))
    base, adjusted = depth(rows)
    names = sorted({rows[j].day for i, j in edges})
    n = len(names)
    draws = np.random.default_rng(0).integers(0, n, size=(4000, n))
    weights = np.array([np.bincount(row, minlength=n) for row in draws])
    for label, data, drop in [("all", base, False), ("without two dates", base, True),
                              ("hour and place", adjusted, False)]:
        buckets = defaultdict(lambda: ([], []))
        tight = []
        for i, j in linked(edges, data):
            if drop and rows[j].day in HEAVY:
                continue
            x, y = data[i], data[j]
            optional = margin(rows[i], rows[j]) <= 0
            buckets[j][int(optional)].append((float(x*y), float((x*x+y*y)/2)))
            if stronger(rows[i], rows[j]):
                tight.append((i, j))
            else:
                assert optional
        print(label, "outer limits over subsets under primary rule")
        for high in (False, True):
            r, pairs, targets = endpoints(list(buckets.values()), high)
            print("max" if high else "min", f"{r:+.10f}", "pairs", pairs, "later", targets)
        score("tighter geometry", rows, tight, data, names, weights)
