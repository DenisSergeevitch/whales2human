"""Post hoc check of the crossed-margin contrast in external-clock-plan.md."""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import fsum, log1p
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def _clock():
    src = Path(__file__).with_name("external_clock.py")
    pin = "4c3bb23ac0563945b56c6561f967e76f977663d38cea92fb6f809ba1c26ab894"
    if (not __debug__ or src.is_symlink() or src.stat().st_size > 100_000
            or sha256(src.read_bytes()).hexdigest() != pin):
        raise ValueError("Check clock module and enable assertions")
    return SimpleNamespace(**runpy.run_path(str(src)))


clock = _clock()
MS = clock.MS


def training(streams):
    # Only q and pi for m,n > 0 enter this contrast. Every level retains m.
    # Conditioning on n in these tables allows omission of all n=0 updates.
    counts = defaultdict(Counter)
    for name in clock.EARLIER:
        for c in clock.sweep.cells(streams[name], outcomes=True):
            if c.m and c.n:
                for h in c.keys:
                    counts[h, c.n][c.x, c.k] += c.weight
    return counts


def scores(counts, keys, n):
    pi = F(1, 2)
    q = [F(1, n+1)]*(n+1)
    for h in keys:
        hist = counts.get((h, n))
        if hist:
            w = hist.total()
            pi = (20*pi + sum(x*v for (x, k), v in hist.items()))/(20+w)
            bins = Counter()
            for (_, k), v in hist.items():
                bins[k] += v
            q = [(20*old + bins[i])/(20+w) for i, old in enumerate(q)]
    assert sum(q) == 1 and min(q) > 0 and 0 < pi < 1
    return pi, [sum(q[:i])-sum(q[i+1:]) for i in range(n+1)]


def marks(name, rows, lines, role, lo, hi):
    # Identify individual marks by file, row and index, even on repeated rows.
    found = set()
    for line in set(lines):
        _, focal, times = rows[line]
        assert focal == role
        first = max(1-role, bisect_right(times, lo))
        for j in range(first, bisect_right(times, hi)):
            found.add((name, line, j))
    assert len(found) == len(lines)
    return frozenset(found)


def pair(a, b, c, d):
    """Common intercept and two endpoint bounds on contrast / strength, then gain at .5."""
    j = (a-b)*(c-d)
    # The mixed derivative divided by strength is (1 + strength*s*t)^-2.
    # Its rectangle mean lies between the tangent at 0 and a chord using
    # the corner average at 1. Negative j reverses their order.
    tangent = j*(1-(a+b)*(c+d)/2)
    chord = j*sum(1/(1+s*t)**2 for s in (a, b) for t in (c, d))/4
    value = log1p(a*c/2)+log1p(b*d/2)-log1p(a*d/2)-log1p(b*c/2)
    return j, min(tangent, chord), max(tangent, chord), value


def contributions(streams, names, counts):
    strata = defaultdict(Counter)
    duration = 0
    for name in names:
        stream = streams[name]
        for cell in clock.sweep.cells(stream, outcomes=True):
            duration += cell.weight
            if cell.m and cell.n:
                t = cell.lo
                a = marks(name, stream[1], cell.cue, 0, t-250*MS, t-50*MS)
                b = marks(name, stream[1], cell.target, 1, t, t+200*MS)
                strata[cell.keys, cell.n][cell.x, cell.k, a, b] += cell.weight

    totals = defaultdict(Counter)
    full = []
    for (keys, n), cells in strata.items():
        w = cells.total()
        pi, u = scores(counts, keys, n)
        xs, ks = Counter(), Counter()
        for (x, k, _, _), v in cells.items():
            xs[x] += v
            ks[k] += v
        if len(xs) < 2 or len(ks) < 2:
            continue

        def gain(x, k):
            return log1p((x-pi)*u[k]/2)

        # Check the pair expansion against the original crossed margins.
        full.append(fsum(v*gain(x, k) for (x, k, _, _), v in cells.items())
                    - fsum(v*z/w*gain(x, k) for x, v in xs.items() for k, z in ks.items()))
        for i, j in combinations(cells, 2):
            x, k, a, b = i
            y, l, c, d = j
            if x == y or k == l:
                continue
            terms = pair(x-pi, y-pi, u[k], u[l])
            weight = cells[i]*cells[j]/w
            groups = ["all", "identical" if a == c and b == d else "other"]
            if groups[1] == "identical":
                assert terms[0] > 0
            if a.isdisjoint(c) and b.isdisjoint(d):
                groups.append("disjoint")
            if len(a) == n == 1:
                groups += [name+" singletons" for name in groups]
            for label in groups:
                for index, term in enumerate(terms):
                    totals[label][index] += weight*term
    assert abs(totals["all"][3]-fsum(full)) < 1e-10
    return {key: tuple(value[i]*18000/duration for i in range(4))
            for key, value in totals.items()}


def synthetic():
    # Two independent prewritten episodes, no influence in either direction.
    # Aligned repeats give positive disjoint terms. Opposite offsets reverse them.
    for offsets, sign in (((0, 0), 1), ((100, -100), -1)):
        rows = {}
        for i, delta in enumerate(offsets):
            z = 6000 + 8000*i
            rows[i] = "test", 0, ((z-420)*MS, z*MS)
            rows[2+i] = "test", 1, ((z+250+delta)*MS,)
        result = contributions({"test": (22000*MS, rows)}, ["test"], {})
        assert result["disjoint"][3]*sign > 0 and result["all"][3]*sign > 0
        assert ("identical" in result) == (sign == 1)
    for a, b in ((F(-2, 5), F(3, 5)), (F(3, 5), F(-2, 5))):
        j, low, high, gain = pair(a, b, F(-1, 3), F(2, 3))
        assert (j+low)/2 <= 2*gain <= (j+high)/2


def main(root):
    synthetic()
    streams = clock.reader.load(root)
    counts = training(streams)
    dates = {d: contributions(streams, names, counts)
             for d, names in clock.dates(streams).items() if d not in clock.EARLIER}
    panels = [("later", clock.LATER)]
    for new in (["091b"], ["100b"], ["091b", "100b"]):
        replace = {tag[:3]: tag for tag in new}
        panels.append(("+".join(new), [replace.get(d[:3], d) for d in clock.LATER]))
    panels.extend(("May-"+tag, [tag, "143"]) for tag in ("140", "140a", "140b"))

    print("Panel, terms, slope at 0, lower and upper endpoint at 1, contribution at .5")
    for title, panel in panels:
        groups = ("all", "identical", "other", "disjoint")
        for name in (*groups, *(label+" singletons" for label in groups)):
            rows = [dates[d].get(name, (0, 0, 0, 0)) for d in panel]
            j, low, high, gain = (sum(x)/len(rows) for x in zip(*rows))
            if name.split()[0] in ("all", "identical"):
                assert min(j, low) > 0
            else:
                assert max(j, high) < 0
            print(title, name, *("%.10g" % z for z in (j, low, high, gain)))


if __name__ == "__main__":
    main(sys.argv[1])
