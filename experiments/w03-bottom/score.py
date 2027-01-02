"""Minimum number of bottom picks for A2 to reach B by B1 in two W03 pairs."""

import sys
from fractions import Fraction as F
from itertools import pairwise
from math import sqrt
from pathlib import Path

import z3 as z

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from w03_delayed_pick import read_cases

# Surface maxima in ms rounded out from the w03-surface replay, then witness depth.
DEPTHS = {1784: (F("13.457"), F("24.975"), 6), 1917: (F("17.180"), F("30.011"), 9)}


def split(times):
    gaps = [b - a for a, b in pairwise(times)]
    for i, g in enumerate(gaps):
        lo, hi = (200, 320) if i < 2 else (100, 200)
        yield g >= lo
        yield g <= hi
    yield 5 * sum(gaps[:2]) >= 7 * sum(gaps[2:])


def solve(marks, fixed, surface=None, *, ordered=False, coupled=False):
    """With a surface bound, relax geometry. Without it, construct one exact layout."""
    s = z.Solver()
    direct = z.RealVector("direct", 10)
    bottom = z.BoolVector("bottom", 10)
    ranks = z.IntVector("rank", 10)
    if ordered:
        for train in (ranks[:5], ranks[5:]):
            s.add(*[a < b for a, b in pairwise(train)])
    delay = z.Real("delay")
    if surface is None:
        # A to recorder takes 20 ms, A to B 15 and B to recorder 5.
        # Direct arrivals differ from emissions by a constant per source.
        emission = direct
        s.add(direct[1] < direct[5], delay > 0, *[z.Not(b) for b in bottom[5:]])
    else:
        emission = z.RealVector("emission", 10)
        reflected = z.RealVector("reflected", 10)
        s.add(direct[1] <= direct[5])
        for i in (0, 1, 2, 3, 5, 6, 7, 8):
            g = emission[i + 1] - emission[i]
            for path in [direct, reflected] if coupled else [direct]:
                gap = path[i + 1] - path[i]
                s.add(1460 * gap >= 1440 * g, 1440 * gap <= 1460 * g)
    s.add(*split(emission[:5]), *split(emission[5:]), z.Distinct(ranks))
    for i, d in enumerate(direct):
        if surface is None:
            picked = d + z.If(bottom[i], delay, 0)
        else:
            extra = z.Real(f"extra{i}")
            s.add(extra >= 0, z.Or(bottom[i], extra <= surface))
            picked = d + extra
            if coupled:
                s.add(reflected[i] >= d, z.Implies(bottom[i], picked == reflected[i]))
        choices = range(10) if fixed is None else [fixed[i]]
        s.add(
            z.Or(
                [
                    z.And(ranks[i] == j, picked >= marks[j] - 2, picked <= marks[j] + 2)
                    for j in choices
                ]
            )
        )

    for k in range(11):
        result = s.check(z.AtMost(*bottom, k))
        if result == z.unknown:
            raise RuntimeError(s.reason_unknown())
        if result == z.sat:
            m = s.model()
            return (
                k,
                [m[r].as_long() for r in ranks],
                [m[d].as_fraction() for d in direct],
                [z.is_true(m[b]) for b in bottom],
                m[delay].as_fraction() if surface is None else None,
            )
    raise RuntimeError("no fit in search family")


def verify(marks, fixed, witness, h, vertical=False, wide=False):
    """Reconstruct emissions and check the moving endpoint range in metres."""
    k, order, direct, bottom, delay = witness
    assert sorted(order) == list(range(10)) and (fixed is None or list(fixed) == order)
    assert sum(bottom) == k and (wide or not any(bottom[5:]))
    b_offset = F(84) if wide else F("7.5")
    receipt = abs(30 - b_offset) / F("1.5")
    times = [d - (20 if i < 5 else b_offset / F("1.5")) for i, d in enumerate(direct)]
    for start in (0, 5):
        a, b, c, d, e = times[start : start + 5]
        assert 200 <= b - a <= 320 and 200 <= c - b <= 320
        assert 100 <= d - c <= 200 and 100 <= e - d <= 200
        assert (c - a) * 5 >= (e - c) * 7
    height2 = (30 + F(3, 2) * delay) ** 2 - 30**2
    assert height2 > 0
    floor = h + 30 + F(3, 4) * delay if vertical else h + sqrt(height2) / 2
    if vertical:
        assert floor > h + max(30, b_offset)

    def flight(duration, separation, image2=0):
        dt = duration / 1000
        distance2 = separation**2 + dt**2 + image2
        assert dt > 0 and distance2 == (1500**2 + 1) * dt**2

    flight(receipt, 30 - b_offset)
    for i, rank in enumerate(order):
        surface = vertical and (i == 3 or (wide and i == 4))
        excess = delay if i < 5 else 60
        picked = direct[i] + (excess if bottom[i] else F(4 * h, 3) if surface else 0)
        assert abs(picked - marks[rank]) <= 2
        offset = 30 if i < 5 else b_offset
        if vertical:
            receiver = 2 * floor - h if bottom[i] else -h if surface else h
            flight(picked - times[i], h + offset - receiver)
        else:
            flight(picked - times[i], offset, height2 if bottom[i] else 0)
    slack = times[5] - times[1] - receipt
    assert slack > 0
    picks = " ".join(str(j + 1) + ("*" if b else "") for j, b in zip(order, bottom))
    depth = f"{float(floor):.4f} m" if k else "unused"
    print(f"  A then B ranks {picks}, bottom {depth}, slack {float(slack):.6f} ms")
    print("  A bottom excess ms", delay if k else 0, "direct ms", *direct)


def vertical_example(marks, wide):
    if wide:
        order = [0, 1, 3, 5, 8, 2, 4, 6, 7, 9]
        errors = [0, 0, 2, -2, 0, 0, 0, 0, 0, 0]
        extra = [132, 0, 0, 28, 28, 0, 60, 0, 0, 0]
    else:
        order = [0, 2, 4, 5, 7, 1, 3, 6, 8, 9]
        errors = [0, -2, 2, -2, 0, 2, 0, 0, 0, 0]
        extra = [112, 112, 112, 16, 0, 0, 0, 0, 0, 0]
    direct = [marks[j] + e - d for j, e, d in zip(order, errors, extra)]
    bottom = [d in (112, 132, 60) for d in extra]
    return sum(bottom), order, direct, bottom, F(extra[0])


def main(path):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    cases = list(read_cases(path))
    for row, marks, chart, histories in cases:
        normal, wide, h = DEPTHS[row]
        fixed = chart[0] + chart[1]
        control = [marks[i] for i in fixed]
        assert all(split(control[:5])) and all(split(control[5:]))
        print(
            row, "histories", *histories, "direct control B1-A2 ms", float(control[5] - control[1])
        )
        for name, assignment in (("fixed", fixed), ("ordered", None), ("free", None)):
            ordered = name == "ordered"
            lower = [
                solve(marks, assignment, limit, ordered=ordered, coupled=c)[0]
                for c in (False, True)
                for limit in (normal, wide)
            ]
            fit = solve(marks, assignment, ordered=ordered)
            assert lower[1] <= lower[0] <= lower[2] <= fit[0]
            assert lower[1] <= lower[3] <= lower[2]
            if ordered:
                assert all(sorted(t) == t for t in (fit[1][:5], fit[1][5:]))
            print(name, "lower (primary, wide)", *lower[:2], "coupled", *lower[2:], "upper", fit[0])
            verify(marks, assignment, fit, h)
            if row == 1917 and ordered:
                for wider, depth in ((False, 12), (True, 21)):
                    example = vertical_example(marks, wider)
                    print(
                        "  vertical",
                        "wide, A4 A5 surface" if wider else "primary, A4 surface",
                        "upper",
                        example[0],
                    )
                    assert lower[2 + wider] == example[0]
                    assert all(sorted(t) == t for t in (example[1][:5], example[1][5:]))
                    verify(marks, None, example, depth, vertical=True, wide=wider)
            else:
                assert lower[2] == lower[3] == fit[0]
            print("  minimum (primary, wide)", *lower[2:])
    print(f"{len(cases)}/2 scored, 0 after dropping 2015-03-26")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
