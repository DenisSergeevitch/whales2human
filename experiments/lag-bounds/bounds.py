"""Necessary depth and movement checks on the paired 241a/b arrivals."""

import runpy
import sys
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS / "depth-delay"))
import run as delay
from run import HOUR, MINUTE, OFFSET, S


class Start(NamedTuple):
    hour: int
    x: Q        # B seconds
    y: Q        # A minus adjusted B, seconds
    z: Q        # arrival depth gap, metres


def sample(marks, pressure, clicks, ms):
    a, b = marks
    q = max(int(a[0]), int(b[0])+OFFSET) + 10860*S
    split = q + 5*HOUR
    end = min(int(a[-1]), int(b[-1])+OFFSET) - MINUTE
    tol = ms*(S//1000)
    rows = []
    for lo, hi, expected in ((q+MINUTE, split, 22 if ms == 5 else 21),
                             (split+MINUTE, end, 20)):
        left = delay.groups(a, lo, hi, 13)
        right = delay.groups(b, lo-OFFSET, hi-OFFSET, 1)
        links, hits, unique = delay.match(left, right, tol)
        reverse = len(delay.match(left, right, tol, True)[0])
        print(ms, "ms whole/eligible A B", left[0], len(left[1]), right[0], len(right[1]),
              "hit/unique/kept/reversed", hits, unique, len(links), reverse)
        if reverse or len(links) != expected:
            raise ValueError("Check the match replay")
        earlier, arrival = [], []
        for i, j in links:
            t, za = clicks[0][i]
            x, zb = clicks[1][j]
            if t != a[i] or x != b[j] or not (za.is_finite() and zb.is_finite()):
                raise ValueError("Check click rows")
            cutoff = x + OFFSET - 10*S
            old = delay.checked_gap(pressure, cutoff)
            if old is None or cutoff >= t:
                raise ValueError("Check earlier pressure coverage")
            p = Start(1+(x+OFFSET-q)//HOUR, Q(x, S), Q(t-x-OFFSET, S), abs(Q(za)-Q(zb)))
            rows.append(p)
            earlier.append(Q(old) - 1500*abs(p.y))
            arrival.append(p.z - 1500*abs(p.y))
        for label, gaps in (("earlier", earlier), ("arrival", arrival)):
            worst = gaps.index(max(gaps))
            print(label, "above 0/30", *[sum(g > h for g in gaps) for h in (0, 30)],
                  "max m/rank", round(float(gaps[worst]), 6), worst+1)
        for h in (0, 30):
            changed = [i for i, (u, w) in enumerate(zip(earlier, arrival), 1)
                       if (u > h) != (w > h)]
            print("changed at", h, "m (period rank, earlier/arrival excess m)",
                  [(i, round(float(earlier[i-1]), 3), round(float(arrival[i-1]), 3))
                   for i in changed])
    return rows


def intersect(current, bands):
    return [(max(a, u), min(b, w)) for a, b in current for u, w in bands
            if a <= w and u <= b]


def band(y, t, width, limit):
    """Closed k interval with |y - k*t| <= width, including constant expressions."""
    if not t:
        return [(-limit, limit)] if abs(y) <= width else []
    return [tuple(sorted(((y-width)/t, (y+width)/t)))]


def allowed(rows, floors, steps, c, h, rate):
    limit = Q(50, 10**6) if rate else Q(1)
    feasible = [(-limit, limit)]
    scale = [p.x if rate else Q(1) for p in rows]
    for i, p in enumerate(rows):
        if floors[i] > h:
            width = (floors[i]-h)/c
            lo, hi = band(p.y, scale[i], width, limit)[0]
            feasible = intersect(feasible, [(-limit, lo), (hi, limit)])
    for i, j, v in steps:
        # ||u| - |w|| = min(|u-w|, |u+w|). Either wearer can emit.
        width = (v+2*h)/c
        bands = []
        for sign in (-1, 1):
            bands.extend(band(rows[i].y + sign*rows[j].y,
                              scale[i] + sign*scale[j], width, limit))
        if len(bands) == 2:
            (a, b), (u, w) = sorted(bands)
            if u <= b:
                bands = [(a, max(b, w))]
        feasible = intersect(feasible, bands)
        if not feasible:
            break
    return sorted(feasible)


def closest(feasible):
    return min((max(a, min(Q(0), b)) for a, b in feasible),
               key=lambda k: (abs(k), k), default=None)


def check(rows, c=1500, h=30, v=3, motion=True, detail=False):
    floors = [p.z for p in rows]
    steps = []
    if motion:
        for i, j in combinations(range(len(rows)), 2):
            dx = rows[i].x - rows[j].x
            da = dx + rows[i].y - rows[j].y
            travel = v*(abs(da) + Q(100005, 100000)*abs(dx))
            floors[i] = max(floors[i], rows[j].z-travel)
            floors[j] = max(floors[j], rows[i].z-travel)
            steps.append((i, j, travel))

    nominal = [c*abs(p.y) for p in rows]
    needs = [((z-h-r)/c, (i,)) for i, (z, r) in enumerate(zip(floors, nominal))]
    needs.extend(((abs(nominal[i]-nominal[j])-vij-2*h)/(2*c), (i, j))
                 for i, j, vij in steps)
    lower, witness = max([(Q(0), ())] + needs, key=lambda t: t[0])
    offset = closest(allowed(rows, floors, steps, c, h, False))
    rates = allowed(rows, floors, steps, c, h, True)
    rate = closest(rates)
    if detail:
        print("raised depth floors", sum(z > p.z for z, p in zip(floors, rows)),
              "nominal movement conflicts", sum(abs(nominal[i]-nominal[j]) > vij+2*h
                                               for i, j, vij in steps), "of", len(steps))
        print("allowed ppm", [(round(float(a*10**6), 9), round(float(b*10**6), 9))
                              for a, b in rates])
        print("rank hour gap_m apparent_m excluded_open_interval_ms (depth alone)")
        for i, p in enumerate(rows):
            if p.z > h:
                width = (p.z-h)/c
                print(i+1, p.hour, *(round(float(x), 9) for x in
                      (p.z, nominal[i], 1000*(p.y-width), 1000*(p.y+width))))
    peaks = []
    for d, r in ((offset, Q(0)), (Q(0), rate)):
        if d is None or r is None:
            continue
        # Recheck the selected value directly instead of using the bands.
        ranges = [c*abs(p.y-d-r*p.x) for p in rows]
        if (any(u+h < z for u, z in zip(ranges, floors)) or
                any(abs(ranges[i]-ranges[j]) > vij+2*h for i, j, vij in steps)):
            raise ValueError("Infeasible clock witness")
        peaks.append(max(abs(d+r*p.x) for p in rows))
    budget = Q(110, 1000)
    decision = ("fail" if lower > budget else
                "pass" if any(m <= budget for m in peaks) else "unresolved")
    return lower, witness, offset, rate, decision, lower in peaks


def report(label, rows, **options):
    lower, witness, offset, rate, decision, sharp = check(rows, **options)

    def show(x, factor=1000):
        return "none" if x is None else f"{float(factor*x):.6f}"

    print(label, "n", len(rows), "bound/constant ms", show(lower), show(offset),
          "rate boundary ppm/peak ms (rounded)", show(rate, 10**6),
          show(None if rate is None else abs(rate)*max(p.x for p in rows)),
          "sharp", sharp, "110 ms", decision, "binding rank/hour",
          [(i+1, rows[i].hour) for i in witness])


if __name__ == "__main__":
    root = Path(sys.argv[1])
    marks, pressure = delay.read(root)
    read_clicks = runpy.run_path(str(EXPERIMENTS / "two-whale-clock/run.py"))["read"]
    clicks = read_clicks(root / "S429C/clall.txt")
    data = sample(marks, pressure, clicks, 5)
    report("depth only", data, motion=False)
    report("joint", data, detail=True)
    for hour in delay.hours(data):
        report(f"omit {hour}", [p for p in data if p.hour != hour])
    for option, values in (("c", (1450, 1550)), ("h", (0, 60)), ("v", (2, 5))):
        for value in values:
            report(f"{option}={value}", data, **{option: value})
    report("2 ms", sample(marks, pressure, clicks, 2))
