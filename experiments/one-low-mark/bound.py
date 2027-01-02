"""Can any common background in the T-5611 bracket give a deficit?
Python 3.12 and NumPy. Pass an output path for the interval table.
"""
import csv
import hashlib
import math
import sys
from collections import Counter
from decimal import Decimal
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / "full-stop"
SHA = {
    "rows-1.csv": "5ae93f78d32394959e6bdbe8229fa3a891db17aae2e5c7d996ada7cbcb30d893",
    "rows-2.csv": "0ade8ed42c7d8a79f2469877f948c25188f4c27024704b58b897ea97380c7448",
    "pairs.csv": "ae1501308fb4863550737dca0b5b724b6ffb1c25a17b1ddcc19cb5676bdbcb85",
}
Q = 10**9  # coefficient and mark bounds in whole billionths


def read(name):
    data = (SOURCE / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        raise ValueError(name + " differs")
    rows = list(csv.DictReader(data.decode().splitlines()))
    for r in rows:
        assert r["sea"] == "gulf"
        assert "_s9" not in r["deployment"] or r["file"][:8] < "20200402"
    return rows


def scale(s):
    v = Decimal(s) * Q
    assert int(v) == v
    return int(v)


def terms(pairs):
    """Sum likeness and slope. Carry a float copy only for diagnostics."""
    value = slope = 0
    exactish = []
    for similarity, a, b in pairs:
        value += scale(similarity)
        product = scale(a) * scale(b)
        slope += math.isqrt(product)
        exactish.append(math.sqrt(product) / Q)
    # The true slope is at least slope/Q and at most (slope + count)/Q.
    return value, slope, slope + len(exactish), math.fsum(exactish)


def mark(rows, label):
    vals = [(r["alike"], r["clear_1"], r["clear_2"]) for r in rows if r["what"] == label]
    value, low, high, slope = terms(vals)
    assert value > 0 and low > 0
    x = value / Q / slope
    print(label, len(vals), f"x={x:.9f}")
    return x, value * Q // high, -(-value * Q // low)


def groups(rows):
    by = {}
    print("table", dict(Counter(r["table"] for r in rows)))
    for kind in ("slow", "pace"):
        same = [r for r in rows if r["table"] == "same" and r["kind"] == kind]
        sure = [r for r in same if r["soon"] == "0" and int(r["goes_on"]) < 3]
        print(kind, "matched", len(same), "sure", len(sure))
        for r in sure:
            key = (r["deployment"], r["encounter"])
            by.setdefault(key, [[], []])[int(kind == "pace")].append(r)
    return {k: g for k, g in by.items() if all(g)}


def summarize(group):
    """For each side the weight on each row is the other count over the total."""
    n, m = map(len, group)
    total, bounds = [], []
    for records, other in zip(group, (m, n)):
        for side in ("after", "before"):
            obs = []
            for r in records:
                assert min(float(r["room"]), float(r["room_before"])) >= 10
                for item in filter(None, r[side].split(";")):
                    delay, likeness, clear = item.split(":")
                    assert float(delay) >= .6
                    if float(delay) <= 10:
                        obs.append((likeness, r["clear"], clear))
            value, low, high, slope = terms(obs)
            total.append([value / Q * other / (n + m), slope * other / (n + m)])
            # Outward division, including if a sum of similarities is negative.
            bounds.append([value * other // (n + m), -(-value * other // (n + m)),
                           low * other // (n + m), -(-high * other // (n + m))])
    return total, bounds


def ratio(total, x):
    a, b, c, d = (total[..., 0] - x * total[..., 1]).T
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where((b > 0) & (c > 0) & (d > 0), a * d / (b * c), np.nan)


def half(total, left, right):
    a, b, c, d = total * [1, -1]
    p = 2 * np.convolve(a, d) - np.convolve(b, c)
    roots = []
    for x in np.polynomial.polynomial.polyroots(p):
        if np.isreal(x) and left <= x.real <= right:
            r = ratio(total, x.real)
            if np.isfinite(r):
                assert abs(r - .5) < 1e-8
                roots.append(float(x.real))
    return roots


def diagnostics(total, draws, left, right, stream):
    for i, x in enumerate([left, right, *half(total, left, right)], 1):
        points = ratio(draws, x)
        r = ratio(total, x)
        if stream == i:
            assert abs(r - {1: 1.00, 2: .08}[i]) < .01
        print(f"x={x:.9f} R={r:.6f} dropped={np.isnan(points).sum()}",
              f"raw upper={np.nanpercentile(points, 97.5):.6f}")
    # First nonpositive one of B,C,D in each draw. #251 exceeds a 2.5% tail.
    intercept = draws[:, 1:, 0]
    slope = draws[:, 1:, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        cut = np.where(intercept <= 0, 0, np.where(slope > 0, intercept / slope, np.inf))
    print("251st failed draw at", f"{np.sort(cut.min(axis=1))[250]:.9f}")


def cell(point, draws, l, h):
    """Exact integer bounds. One extra leading axis for each of the 10,000 draws."""
    def limits(t):
        return Q * t[..., 0] - h * t[..., 3], Q * t[..., 1] - l * t[..., 2]

    low, high = limits(point)
    if min(low) <= 0:
        return 0, 0
    top, bottom = high[0] * high[3], low[1] * low[2]
    low, high = limits(draws)
    num, den = low[:, 0] * low[:, 3], high[:, 1] * high[:, 2]
    good = (low > 0).all(axis=1) & (num > den) & (num * bottom > den * top)
    n = int(good.sum())
    if n < 251:
        return n, 0
    # Report a further numerical floor on the raw upper percentile.
    floors = num[good] * 10**6 // den[good]
    return n, sorted(floors)[-251]


def cover(point, draws, l, h, depth=0):
    n, floor = cell(point, draws, l, h)
    if n >= 251 or depth >= 24 or h - l < 2:
        yield l, h, n, floor
    else:
        mid = (l + h) // 2
        yield from cover(point, draws, l, mid, depth + 1)
        yield from cover(point, draws, mid, h, depth + 1)


def matrices(g, rows):
    rng = np.random.default_rng(20261230)
    yield 1, rng.multinomial(46, np.ones(46) / 46, 10000)
    rng.multinomial(46, np.ones(46) / 46, 10000)  # intervening late-window draw
    yield 2, rng.multinomial(46, np.ones(46) / 46, 10000)

    # Date supplement. Derive the dates from all files of each encounter.
    days = {k: set() for k in g}
    for row in rows:
        key = (row["deployment"], row["encounter"])
        if key in g:
            t = datetime.strptime(row["file"], "%Y%m%d_%H%M%S")
            days[key].update((t.date(), (t + timedelta(hours=1)).date()))
    blocks = []
    for key in g:
        links = [b for b in blocks if any(days[key] & days[a] for a in b)]
        merged = {key}.union(*links)
        blocks = [b for b in blocks if b not in links] + [merged]
    blocks.sort(key=lambda b: min(list(g).index(k) for k in b))
    print("connected date components", len(blocks))
    for block in blocks:
        if len(block) > 1:
            ds = set.union(*(days[k] for k in block))
            print("joined", ",".join(k[1] for k in g if k in block), *sorted(ds))
    use = np.array([[int(k in b) for k in g] for b in blocks])
    rng = np.random.default_rng(20261230)
    size = len(blocks)
    yield "days", rng.multinomial(size, np.ones(size) / size, 10000) @ use


def run(table):
    r = read("rows-1.csv") + read("rows-2.csv")
    p = read("pairs.csv")
    left, low, start = mark(p, "minutes")
    right, _, end = mark(p, "together")
    g = groups(r)
    assert (len(g), np.sum([len(s) for s, _ in g.values()]),
            np.sum([len(f) for _, f in g.values()])) == (46, 571, 608)
    print("matched encounters", len(g), "slow 571 pace 608")
    print("distinct file start dates", len({r["file"][:8] for both in g.values()
                                            for rows in both for r in rows}))
    floats, fixed = zip(*(summarize(pair) for pair in g.values()))
    floats = np.array(floats)
    total = floats.sum(axis=0)
    print("omit deployment encounter file_dates slow pace R_minutes R_together half_roots")
    for ((dep, key), (a, b)), sub in zip(g.items(), floats):
        v = total - sub
        roots = [f"{x:.9f}" for x in half(v, left, right)]
        dates = sorted({r["file"][:8] for r in a + b})
        print("omit", dep, key, ",".join(dates), len(a), len(b),
              f"{ratio(v, left):.6f}", f"{ratio(v, right):.6f}", *(roots or ["-"]))

    # int64 for the counts times coefficients only. Use unbounded Python
    # integers for interval endpoints, products and comparisons thereafter.
    fixed = np.asarray(fixed, dtype=np.int64)
    point = fixed.sum(axis=0).astype(object)
    table.writerow(["matrix", "range", "left_1e9", "right_1e9", "witnesses", "floor_1e6"])
    for stream, w in matrices(g, r):
        assert int(np.abs(fixed).max()) * int(w.sum(axis=1).max()) < 2**62
        print("matrix", stream, "sha256(i4le)", hashlib.sha256(w.astype("<i4").tobytes()).hexdigest())
        diagnostics(total, (w @ floats.reshape(46, -1)).reshape(-1, 4, 2), left, right, stream)
        drawn = (w @ fixed.reshape(46, -1)).reshape(-1, 4, 4).astype(object)
        for name, l, h in [("primary", low, end), ("extension", 0, start)]:
            cells = list(cover(point, drawn, l, h))
            table.writerows((stream, name, *row) for row in cells)
            print(name, "cells", len(cells), "min witnesses", min(c[2] for c in cells),
                  "percentile floor", f"{min(c[3] for c in cells) / 10**6:.6f}",
                  "unresolved", sum(c[2] < 251 for c in cells))


if __name__ == "__main__":
    with open(sys.argv[1], "w", newline="") as f:
        run(csv.writer(f, lineterminator="\n"))
