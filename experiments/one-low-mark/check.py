"""Second implementation. Check coverage and the 251-draw bounds directly.
Use exact encounter weights and quadratic Bernstein coefficients instead of
bounding a ratio by opposite endpoints. Read cells.csv, never import bound.py.
"""
import calendar
import csv
import hashlib
import math
import sys
import time
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "full-stop"
SCALE = 10**13
X = 10**9


def read(name, digest):
    data = (DATA / (name + ".csv")).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    return list(csv.reader(data.decode().splitlines()))[1:]


def unit(s):
    x = Fraction(s) * SCALE
    assert x.denominator == 1
    return x.numerator


def clarity(a, b):
    n = unit(a) * unit(b)
    u = int(Decimal(n).sqrt())
    assert u * u <= n < (u + 1)**2
    return u


def endpoints():
    rows = read("pairs", "ae1501308fb4863550737dca0b5b724b6ffb1c25a17b1ddcc19cb5676bdbcb85")
    for kind in ("minutes", "together"):
        rows_here = [(unit(x), clarity(a, b)) for sea, _, _, _, k, x, a, b in rows
                     if sea == "gulf" and k == kind]
        top, low = map(sum, zip(*rows_here))
        yield Fraction(top, low + len(rows_here)), Fraction(top, low)


def encounter_sums(index):
    rows = read("rows-1", "5ae93f78d32394959e6bdbe8229fa3a891db17aae2e5c7d996ada7cbcb30d893")
    rows += read("rows-2", "0ade8ed42c7d8a79f2469877f948c25188f4c27024704b58b897ea97380c7448")
    slow, pace = defaultdict(list), defaultdict(list)
    for row in rows:
        if row[0] != "gulf" or row[5] != "same" or row[6] not in ("slow", "pace"):
            continue
        if int(row[13]) or int(row[14]) >= 3:
            continue
        dest = slow if row[6] == "slow" else pace
        dest[tuple(row[:3])].append(row)
    order = [key for key in slow if key in pace]
    for row in rows:
        key = tuple(row[:3])
        if key in order:
            start = calendar.timegm(time.strptime(row[3], "%Y%m%d_%H%M%S"))
            index[start // 86400].add(order.index(key))
            index[(start + 3600) // 86400].add(order.index(key))
    assert (len(order), sum(len(slow[k]) for k in order), sum(len(pace[k]) for k in order)) == (46, 571, 608)
    base = math.lcm(*(len(slow[k]) + len(pace[k]) for k in order))
    for key in order:
        n, m = len(slow[key]), len(pace[key])
        line = []
        for calls, mult in [(slow[key], m), (pace[key], n)]:
            for col in (18, 17):
                v = w = count = 0
                for r in calls:
                    for triple in filter(None, r[col].split(";")):
                        seconds, alike, c = triple.split(":")
                        if Decimal(seconds) <= 10:
                            v += unit(alike)
                            w += clarity(c, r[12])
                            count += 1
                # The common denominator cancels. Keep exact per-row weights.
                k = mult * (base // (n + m))
                line.extend([v * k * X, w * k, (w + count) * k])
        yield line


def limits(row, l, h):
    """Return lower and upper endpoints of four affine functions."""
    low = [(a - c * l, a - c * h) for a, _, c in row]
    high = [(a - b * l, a - b * h) for a, b, _ in row]
    return low, high


def controls(u, v):
    # Multiply endpoint values of two lines in the quadratic Bernstein basis.
    # The middle coefficient has a factor 1/2 in both competing products.
    a, b = u
    c, d = v
    return (a*c, a*d + b*c, b*d)


def proves(point, rows, l, h, floor):
    low, high = limits(point, l, h)
    assert min(x[1] for x in low) > 0
    top = controls(high[0], high[3])
    bottom = controls(low[1], low[2])
    # Every product ratio lies between its three ratios of coefficients
    # because the basis functions are nonnegative throughout the cell.
    threshold = max(Fraction(1), Fraction(floor, 10**6),
                    *(Fraction(a, b) for a, b in zip(top, bottom)))
    p, q = threshold.numerator, threshold.denominator
    seen = 0
    for row in rows:
        low, high = limits(row, l, h)
        if min(x[1] for x in low) <= 0:
            continue
        top = controls(low[0], low[3])
        bottom = controls(high[1], high[2])
        if all(a * q > b * p for a, b in zip(top, bottom)):
            seen += 1
            if seen >= 251:
                return True
    return False


def run(path):
    (a, b), (_, c) = endpoints()
    by_day = defaultdict(set)
    coeff = np.array(list(encounter_sums(by_day)), dtype=object)
    point = coeff.sum(axis=0).reshape(4, 3).tolist()
    with open(path) as handle:
        intervals = list(csv.DictReader(handle))
    rng = np.random.default_rng(20261230)
    primary = [rng.multinomial(46, np.full(46, 1/46), size=10000) for _ in range(3)]
    ids = list(range(46))
    for day in by_day.values():
        connected = {ids[i] for i in day}
        ids = [min(connected) if i in connected else i for i in ids]
    units = sorted(set(ids))
    n = len(units)
    dates = np.random.default_rng(20261230).multinomial(n, np.full(n, 1/n), 10000)
    dates = dates[:, [units.index(i) for i in ids]]
    for matrix, samples in [("1", primary[0]), ("2", primary[2]), ("days", dates)]:
        rows = (samples @ coeff).reshape(-1, 4, 3).tolist()
        for name, start, stop in [("primary", a, c), ("extension", 0, b)]:
            prev = None
            n = 0
            for r in intervals:
                if (r["matrix"], r["range"]) != (matrix, name):
                    continue
                l, h = int(r["left_1e9"]), int(r["right_1e9"])
                assert l < h and (l <= start * X if prev is None else l == prev)
                assert proves(point, rows, l, h, int(r["floor_1e6"]))
                prev = h
                n += 1
            assert prev is not None and prev >= stop * X
            print(matrix, name, n, "cells cover the marks, 251 witnesses per floor verified")


if __name__ == "__main__":
    run(sys.argv[1])
