"""T-4409. Exact scope of the robust gain comparison."""

from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import weights as W
from tetra import UNIT, ZERO, average, certify, scale
from forecast import clock, fmt, timeline


def derivatives(days, data, mode):
    """Directional derivatives for one feasible order, using direct Brier scores."""
    output = {}
    for d, model in days.items():
        stamps = timeline(d, data[d], mode, Counter())
        slopes = []
        for j in range(4, len(stamps)):
            window = stamps[j-4:j+1]
            if mode == "single" and any(len(s.labels) != 1 for s in window):
                continue
            if any(not s.labels for s in window):
                continue
            if any(b.t > a.t+10 for a, b in zip(window, window[1:])):
                continue
            if max(s.done for s in window[:-1])+1 >= stamps[j].t:
                continue
            first = min(stamps[j].labels)
            laws = [[Q(s.labels.count(k), len(s.labels)) for k in range(4, 8)] for s in window[:4]]
            q = average(laws)

            def loss(v):
                return sum((p-int(k == first))**2 for k, p in enumerate(v, 4))
            diffs = []
            for n in range(1, 4):
                recent = average(laws[-n:])
                half = average([q, recent])
                diffs.append(4*(loss(q)-loss(half))-(loss(q)-loss(recent)))
            slopes.append(diffs)
        assert len(slopes) == model.windows
        output[d] = average(slopes)
        for k, e in enumerate(UNIT):
            bounds = model.gain(e)
            value = output[d][k]-model.h[k][k]
            assert bounds[0] <= value <= bounds[2]
    return output


def years(days, data, mode):
    fixed = derivatives(days, data, mode)
    print(mode, "held year rank, zero optimum outside year, derivatives IN year, certificate")
    for j, year in enumerate(sorted(set(d[:4] for d in days)), 1):
        outside = W.combine([m for d, m in days.items() if d[:4] != year])
        gain, _, _ = outside.fit(True)
        if gain == 0:
            certify(ZERO, outside.base, outside.groups, outside.h)
        deriv = average([v for d, v in fixed.items() if d[:4] == year])
        print(j, gain == 0, *map(fmt, deriv), max(deriv) <= 0)


def one_direction(model):
    print("Newest stamp only. Linear, penalty, best weight, best gain")
    full = model.gain(UNIT[0])
    half = model.gain(scale(UNIT[0], Q(1, 2)))
    for i, name in enumerate(("adverse", "mean")):
        slope = 4*half[i]-full[i]
        cost = slope-full[i]
        assert cost == model.h[0][0] > 0
        z = max(Q(0), min(Q(1), slope/(2*cost)))
        high = model.gain(scale(UNIT[0], z))[i]
        assert high == slope*z-cost*z*z
        print(name, *map(fmt, (slope, cost, z, high)), "positive", high > 0)


if __name__ == "__main__":
    data, _ = clock.load()
    main = W.sample(data, "main")
    years(main, data, "main")
    one_direction(W.combine(list(main.values())))
    years(W.sample(data, "single"), data, "single")
