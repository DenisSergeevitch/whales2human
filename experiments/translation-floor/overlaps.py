"""Audit one withheld credit at a time without requiring a constant displacement."""

import json
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import observations as obs
import trajectories as tr

V = 5
C = 1500


def key(pair):
    return f"{pair.a.line}.{pair.a.index + 1}"


def material(data):
    rejected = []
    pairs = obs.read(data, rejected=rejected)
    assert len(rejected) == 12 and sum(q.credited for q in rejected) == 5
    rows = obs.records(data / "s19a.csv")
    a, b = [obs.marks(rows[j - 2], j, s) for s, j in enumerate((2186, 2473))]
    other = [obs.Pair(x, y, False) for x, y in zip(a, b, strict=True)]
    assert other[0] == pairs[139] and len(other) == 5
    early = [q for q in rejected if q.a.line == 2187]
    assert [q.a.index for q in early] == [0, 1] and [q.b.index for q in early] == [0, 1]
    return pairs, rejected, other, early


def budgets(p, error=obs.TOL, shift=F(0)):
    # Simultaneous spacing at nominal A. Bound both local errors and |B clock offset change| <= shift.
    delta = p.b.when() - p.a.when()
    limit = obs.RATE * error + shift
    first = delta + limit
    last = delta - limit
    lo = max(F(0), C * (-first - error) - V * (error + abs(first)), C * (last - error) - V * (error + abs(last)))
    hi = C * (first + error) + V * (error + abs(first))
    return lo, hi


def radius(excess):
    return excess * (C - V) / (2 * C)


def chord(left, middle, right, error=obs.TOL, shift=F(0)):
    a = middle.a.when() - left.a.when()
    b = right.a.when() - middle.a.when()
    assert a > 0 and b > 0 and left.credited and right.credited
    l = budgets(left, error, shift)[1]
    m = budgets(middle, error, shift)[0]
    r = budgets(right, error, shift)[1]
    return radius(m - (b * l + a * r) / (a + b) - 2 * a * b)


def best(pairs):
    by_time = sorted(pairs, key=lambda p: p.a.when())
    ends = [(q.a.when(), budgets(q)[1], key(q)) for q in by_time if q.credited]
    k = min(z[1] for z in ends)
    winner = (F(0), ())
    for p in by_time:
        t = p.a.when()
        m = budgets(p)[0]
        if m - k <= winner[0]:
            continue
        for u, h, label in ends:
            winner = max(winner, (m - h - 2 * V * abs(u - t), (label, key(p))))
        left = [(t - u, h, i) for u, h, i in ends if u < t][::-1]
        right = [(v - t, h, j) for v, h, j in ends if v > t]
        for a, l, i in left:
            for b, r, j in right:
                if m - k - 2 * a * b <= winner[0]:
                    break
                score = m - (b * l + a * r) / (a + b) - 2 * a * b
                winner = max(winner, (score, (i, key(p), j)))
    return radius(winner[0]), winner[1]


def cut(test):
    """Last integer extra nanosecond that still strictly excludes five metres."""
    lo, hi = 0, 1000000
    assert test(lo) > 5 >= test(hi)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if test(m) > 5:
            lo = m
        else:
            hi = m
    return lo


def score(pairs, rejected, other, early):
    print("withheld by guard, one-based click indices")
    for p in rejected:
        print(key(p), f"{p.b.line}.{p.b.index + 1}", int(p.credited))
    print("2186 ordinal, nominal A-B lag ns, local elapsed A-B ns")
    for i, p in enumerate(other, 1):
        gap = p.a.t - other[0].a.t - p.b.t + other[0].b.t
        print(i, round(10**9 * (p.a.when() - p.b.when())), round(10**9 * gap))
    for j in range(2):
        x, y = other[j + 1], early[j]
        print(
            "2187",
            j + 1,
            "minus neighbour in local ns",
            round((y.a.t - x.a.t) * 10**9),
            round((y.b.t - x.b.t) * 10**9),
        )
    for p in [None] + [q for q in rejected if q.credited]:
        floor, combo = best(pairs + ([p] if p else []))
        print("add", key(p) if p else "-", "radius lower um", floor * 10**6 // 1, "using", *combo)
    left, middle = pairs[138:140]
    print("alternative times for the first withheld credit, one counted emission")
    for a, b in product([early[0].a, other[1].a], [early[0].b, other[1].b]):
        point = obs.Pair(a, b, True)
        floor = chord(left, middle, point)
        plus = cut(lambda n, point=point: chord(left, middle, point, shift=F(n, 10**9)))
        extra = cut(lambda n, point=point: chord(left, middle, point, error=obs.TOL + F(n, 10**9)))
        print(a.line, b.line, "radius lower um", floor * 10**6 // 1, "shift ns", plus, "extra local ns", extra)


def run(data, prh):
    pairs, rejected, other, early = material(data)
    score(pairs, rejected, other, early)
    pressure = obs.depths(prh, pairs)
    for name, radius, shift, omit, added in [
        ("narrow", 3202075, 0, False, []),
        ("shift", 3200000, 5, False, []),
        ("delete", 3200000, 0, True, []),
        ("without-start", 3200000, 0, True, early),
        ("second", 5000000, 0, False, early[1:]),
        ("both", 5550000, 0, False, early),
    ]:
        extra = added + other[3:]
        print(name, "plus", *(key(p) for p in extra))
        source = json.loads((BASE / f"{name}.json").read_text())
        assert source["offset_um"] == radius
        tr.verify(pairs, pressure, source, F(shift, tr.MICRO), omit, True, extra=extra)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
