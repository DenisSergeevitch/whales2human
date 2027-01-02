"""Exact within-encounter balance of #4386's two history measures."""
import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean

from scipy.optimize import linprog

DATA = Path(__file__).resolve().parents[1] / "group-turns"
NAMES = ("encounters", "moments", "pieces")
PINS = {
    "new": (
        "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58",
        "7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0",
        "58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa",
    ),
    "known": (
        "f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed",
        "f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de",
        "372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285",
    ),
}
GRID = {60 * k for k in range(-48, 55, 3) if abs(k) >= 15} | {0}


def read(panel, name):
    p = DATA / panel / (name + ".csv")
    if hashlib.sha256(p.read_bytes()).hexdigest() != PINS[panel][NAMES.index(name)]:
        raise ValueError(p.name)
    with p.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def linked_dates(roster):
    clusters = []
    for key, r in roster.items():
        t = datetime.fromtimestamp(float(r["clock"]), timezone.utc)
        days = {(t + timedelta(hours=h)).date().isoformat() for h in (-2, 0, 2)}
        if r["deployment"].endswith("_s9"):
            assert max(days) < "2020-04-02"
        keys = {key}
        for dates, ids in clusters.copy():
            if dates & days:
                clusters.remove((dates, ids))
                days.update(dates)
                keys.update(ids)
        clusters.append((days, keys))
    return {k: min(days) for days, keys in clusters for k in keys}


def observations(panel):
    roster = {int(r["encounter"]): r for r in read(panel, "encounters")}
    linked = linked_dates(roster)
    parts = defaultdict(list)
    for r in read(panel, "pieces"):
        v = F(r["way"])
        parts[int(r["encounter"])].append((int(r["at"]), (v >= F(3, 10)) - (v <= F(-3, 10))))
    moments = defaultdict(dict)
    for r in read(panel, "moments"):
        k, m = int(r["encounter"]), int(r["moment"])
        assert m in GRID and m not in moments[k] and k in roster
        if r["whole"] != "1":
            continue
        p = parts[k]
        future = [v for t, v in p if m + 360 < t <= m + 1080]
        net = F(r["net"])
        assert [future.count(i) for i in (-1, 0, 1)] == [int(r[x]) for x in ("rising", "level", "sinking")]
        assert abs(net - F(sum(future), len(future) + 3)) <= F(51, 10**6)
        past = [v for t, v in p if m - 900 < t <= m]
        quiet = sum(m - 360 < t <= m for t, _ in p)
        moments[k][m] = F(sum(past), len(past) + 3), quiet, net
    for k, values in sorted(moments.items()):
        if 0 in values and len(values) >= 6:
            x, y, z = values[0]
            # Each column is a control minus call in history and call minus control in outcome.
            data = [(m, a - x, b - y, z - u) for m, (a, b, u) in sorted(values.items()) if m]
            yield k, linked[k], roster[k]["deployment"], data


def vertices(data):
    """Barycentric weights of the origin. Scale x once to keep determinants integral."""
    scale = math.lcm(*(x.denominator for _, x, _, _ in data))
    points = [(m, int(x * scale), y, z) for m, x, y, z in data]
    for a in points:
        if a[1:3] == (0, 0):
            yield (a,), (1,)

    def cross(a, b):
        return a[1] * b[2] - a[2] * b[1]

    for a, b in combinations(points, 2):
        if not cross(a, b) and a[1]*b[1] + a[2]*b[2] < 0:
            j = 1 if a[1] else 2
            yield (a, b), (abs(b[j]), abs(a[j]))
    for a, b, c in combinations(points, 3):
        u, v, w = cross(b, c), cross(c, a), cross(a, b)
        if min(u, v, w) > 0 or max(u, v, w) < 0:
            yield (a, b, c), (abs(u), abs(v), abs(w))


def extremes(data):
    lo = hi = None
    for pts, weights in vertices(data):
        den = sum(weights)
        gap = sum(p[3]*w for p, w in zip(pts, weights)) / den
        if lo is None or gap < lo[0] or gap > hi[0]:
            assert all(not sum(p[j]*w for p, w in zip(pts, weights)) for j in (1, 2))
            chosen = ",".join(f"{p[0]}@{F(w, den)}" for p, w in zip(pts, weights))
            if lo is None or gap < lo[0]:
                lo = gap, chosen
            if hi is None or gap > hi[0]:
                hi = gap, chosen
    return (lo, hi) if lo is not None else None


def check(data, answer):
    """Solve the full program with no restriction on the number of weights."""
    _, x, y, z = zip(*data)
    for i, sign in enumerate((1, -1)):
        r = linprog([sign*float(v) for v in z], A_eq=[[1]*len(x), list(map(float, x)), y],
                    b_eq=[1, 0, 0], bounds=(0, None), method="highs")
        if answer is None:
            assert r.status == 2
        else:
            assert r.success and abs(sign*r.fun - float(answer[i][0])) < 1e-7


def fmt(x):
    return f"{float(x):+.6f}" if x is not None else "-"


def show(name, rows):
    print(name, len(rows), *(fmt(mean(r[j] for r in rows)) if rows else "-" for j in ("all", "lo", "hi")))


def audit(panel):
    print("\nPANEL", panel)
    rows = []
    for k, day, dep, data in observations(panel):
        strict = [v for m, x, y, v in data if x <= F(1, 10**9) and y <= 0]
        rows.append(dict(k=k, day=day, dep=dep, data=data, all=mean(p[3] for p in data),
                         strict=mean(strict) if strict else None))
    a = mean(r["all"] for r in rows)
    s = [r["strict"] for r in rows if r["strict"] is not None]
    print("replay all / strict", len(rows), fmt(a), len(s), fmt(mean(s)))
    if panel == "new":
        assert (len(rows), len(s)) == (73, 59)
        assert abs(a-.115) <= .001 and abs(mean(s)-.031) <= .001
    else:
        assert len(rows) == 87
    print("encounter linked_date deployment uniform strict min max / witnesses in seconds@weight")
    supported, missed = [], []
    side = Counter()
    for r in rows:
        data = r["data"]
        for label, sign in (("before", -1), ("after", 1)):
            sub = [p for p in data if p[0]*sign > 0]
            side[label] += int(next(vertices(sub), None) is not None)
        limits = extremes(data)
        check(data, limits)
        print(r["k"], r["day"], r["dep"], fmt(r["all"]), fmt(r["strict"]), end=" ")
        if limits is None:
            missed.append(r["all"])
            print("outside")
            continue
        (low, lw), (high, hw) = limits
        print(fmt(low), fmt(high), lw, hw)
        r.update(lo=low, hi=high)
        supported.append(r)
        side["single"] += int(any(x == y == 0 for m, x, y, v in data))
        side["positive" if low > 0 else "negative" if high < 0 else "covers zero"] += 1
    print("support / signs", sorted(side.items()))
    print("unsupported, uniform", len(missed), fmt(mean(missed)) if missed else "-")
    print("sample n uniform min max")
    show("balanced", supported)
    both = [r for r in supported if r["strict"] is not None]
    show("also strict", both)
    print("strict there", fmt(mean(r["strict"] for r in both)) if both else "-")
    if min(len({r[key] for r in supported}) for key in ("day", "dep")) < 2:
        print("insufficient support")
        return
    minima = [mean(r["lo"] for r in supported)]
    for key in ("day", "dep"):
        drops = []
        for value in sorted({r[key] for r in supported}):
            rest = [r for r in supported if r[key] != value]
            drops.append(tuple(mean(r[j] for r in rest) for j in ("lo", "hi")))
            if key == "dep":
                print("without", value, len(rest), *map(fmt, drops[-1]))
        print("omitting", key, len(drops), "groups, min and max of each limit",
              *(fmt(x) for seq in zip(*drops) for x in (min(seq), max(seq))))
        minima.extend(lo for lo, _ in drops)
    print("positive throughout", min(minima) > 0,
          "both signs attainable", minima[0] < 0 < mean(r["hi"] for r in supported))


if __name__ == "__main__":
    for points, expected in [([(1, 1, 1, F(0))], None),
                             ([(1, -1, 1, F(1)), (2, 1, 1, F(1)), (3, 0, -1, F(0))], (F(1, 2), F(1, 2))),
                             ([(1, 0, 0, F(-1)), (2, -1, 0, F(1)), (3, 1, 0, F(1))], (-1, 1))]:
        answer = extremes(points)
        assert (tuple(x[0] for x in answer) if answer else None) == expected
        check(points, answer)
    for name in ("new", "known"):
        audit(name)
    print("Synthetic examples and full linear programs agree.")
