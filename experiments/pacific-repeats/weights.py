"""T-4409. Optimize all monotone weights and test on left-out calendar years."""

from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forecast as F
from tetra import UNIT, ZERO, add, average, dot, grid_check, optimum, product, scale, sub


def examples():
    # Interior, boundary, kink and flat-face optima.
    cases = [
        ((Q(1, 2),)*3, {}, UNIT, (Q(1, 4),)*3),
        ((Q(2),)*3, {}, UNIT, (Q(1, 3),)*3),
        (ZERO, {UNIT: Q(1)}, UNIT, (Q(1, 6),)*3),
        (ZERO, {UNIT: Q(1)}, (ZERO,)*3, (Q(1, 3),)*3),
        (ZERO, {}, (ZERO,)*3, ZERO),
        ((Q(1), Q(1), Q(0)), {}, (ZERO,)*3, UNIT[1]),
    ]
    for a, g, h, expected in cases:
        high, x, _ = optimum(a, g, h)
        assert x == expected
        grid_check(a, g, h, high)
    print("Toy optima verified", len(cases))


class Model:
    def __init__(self):
        self.base = ZERO
        self.linear = ZERO
        self.h = [ZERO]*3
        self.groups = Counter()
        self.windows = 0

    def append(self, past, target):
        self.windows += 1
        laws = [[Q(s.labels.count(k), len(s.labels)) for k in range(4, 8)] for s in past]
        q = average(laws)
        shifts = [sub(average(laws[-i:]), q) for i in [1, 2, 3]]
        for j, a in enumerate(shifts):
            self.h[j] = add(self.h[j], tuple(dot(a, b) for b in shifts))
        vectors = [tuple(2*(d[t-4]-dot(d, q)) for d in shifts) for t in target.labels]
        self.linear = add(self.linear, average(vectors))
        ref = min(vectors)
        self.base = add(self.base, ref)
        if max(vectors) != ref:
            key = tuple(sorted(set(sub(v, ref) for v in vectors)))
            self.groups[key] += 1

    def rescale(self, n):
        w = Q(1, n)
        self.h = [scale(row, w) for row in self.h]
        self.base = scale(self.base, w)
        self.linear = scale(self.linear, w)
        for k in self.groups:
            self.groups[k] *= w

    def gain(self, x):
        penalty = dot(product(self.h, x), x)
        fix = dot(self.base, x)-penalty
        lo = hi = fix
        for g, w in self.groups.items():
            vals = [dot(x, r) for r in g]
            lo += w*min(vals)
            hi += w*max(vals)
        return lo, dot(self.linear, x)-penalty, hi

    def fit(self, robust):
        args = (self.base, self.groups, self.h) if robust else (self.linear, {}, self.h)
        best, x, pieces = optimum(*args)
        assert self.gain(x)[0 if robust else 1] == best
        grid_check(*args, best)
        return best, x, pieces


def combine(days):
    panel = Model()
    for model in days:
        panel.windows += model.windows
        panel.h = [add(a, b) for a, b in zip(panel.h, model.h, strict=True)]
        panel.base = add(panel.base, model.base)
        panel.linear = add(panel.linear, model.linear)
        panel.groups.update(model.groups)
    panel.rescale(len(days))
    return panel


ORIGINAL = (Q(1, 8), Q(0), Q(0))


def sample(data, mode):
    selected = {}
    for d, rows in sorted(data.items()):
        s = F.timeline(d, rows, mode, Counter())
        check = F.evaluate(s, mode, Counter())
        model = Model()
        for j in range(4, len(s)):
            window = s[j-4:j+1]
            if any(not x.labels for x in window):
                continue
            if mode == "single" and any(len(x.labels) != 1 for x in window):
                continue
            if max(b.t-a.t for a, b in zip(window, window[1:])) > 10:
                continue
            if s[j].t-1 <= max(x.done for x in window[:4]):
                continue
            model.append(window[:4], s[j])
        if model.windows >= 10:
            model.rescale(model.windows)
            assert check[0] == model.windows
            assert model.gain(ORIGINAL) == check[-1][:3]
            selected[d] = model
        else:
            assert check is None
    return selected


def coeffs(x):
    return [(1-sum(x))/4+sum(x[k]/(k+1) for k in range(3-j, 3)) for j in range(4)]


def report(days, mode, robust):
    full = combine(list(days.values()))
    print("\n", mode, "adverse" if robust else "mean", "dates, windows", len(days), full.windows)
    print("Fixed gain range, mean in middle", *map(F.fmt, full.gain(ORIGINAL)))
    best, x, pieces = full.fit(robust)
    weights = coeffs(x)
    assert sum(weights) == 1 and sorted(weights) == weights
    print("Pooled optimum", F.fmt(best), "positive", best > 0, "direction triangles", pieces)
    print("Weights oldest to newest", *map(F.fmt, weights))
    print("Pooled lower, mean, upper", *map(F.fmt, full.gain(x)))
    cv, year_lower = [], []
    print("Held year rank | dates | fitted weights | lower, mean, upper")
    for j, year in enumerate(sorted(set(d[:4] for d in days)), 1):
        train = combine([m for d, m in days.items() if d[:4] != year])
        _, vector, _ = train.fit(robust)
        held = [m.gain(vector) for d, m in days.items() if d[:4] == year]
        cv.extend(held)
        year_lower.append(average(held)[0])
        print(j, len(held), *map(F.fmt, coeffs(vector)), *map(F.fmt, average(held)))
    gain = average(cv)
    print("Cross-fitted lower, mean, upper", *map(F.fmt, gain))
    print("Positive lower, years", sum(t > 0 for t in year_lower), "/", len(year_lower))
    if mode == "main" and robust:
        print("Transfers", gain[0] > 0 and min(year_lower) > 0)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    examples()
    data, _ = F.clock.load()
    main = sample(data, "main")
    report(main, "main", True)
    report(main, "main", False)
    report(sample(data, "single"), "single", True)
